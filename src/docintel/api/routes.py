"""The endpoints a client calls with its key. Each reaches only its own documents."""

from dataclasses import dataclass
from datetime import date
from typing import Annotated, Any, Literal
from uuid import UUID

import pypdfium2
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)
from pydantic import BaseModel, ValidationError

from docintel.api.dependencies import Services, current_client, retry_after, services
from docintel.domain.fields import CLAUSE_FIELD_NAMES
from docintel.domain.record import ContractRecord, checked_value
from docintel.parsing.parsers import choose_parser
from docintel.parsing.pdfium import count_pages
from docintel.storage.corrections import NoRecordError, add_correction
from docintel.storage.deletion import JobRunningError, delete_upload
from docintel.storage.uploads import (
    ClauseCount,
    DayLimitError,
    NoServiceRunError,
    NotFailedError,
    Upload,
    UploadSummary,
    add_upload,
    count_clauses,
    list_uploads,
    read_pdf,
    read_upload,
    retry_upload,
)

# CUAD's largest PDF is 3.7 MB and 154 pages; a 300-page scan is about 24 MB.
MAX_UPLOAD_BYTES = 25 * 1024 * 1024
MAX_PAGES = 300
# A file name longer than any a system writes is cut, not stored whole.
MAX_FILE_NAME = 255

router = APIRouter(prefix="/v1")

ClientId = Annotated[UUID, Depends(current_client)]
Reached = Annotated[Services, Depends(services)]


class Correction(BaseModel):
    """A reviewer's value for one field, in the form the record holds it.

    Such as true for a clause, "2024-01-31" or "perpetual" for an expiration
    date, or {"amount": 30, "unit": "days"} for a duration. The model's own
    value confirms the field.
    """

    value: Any


@dataclass(frozen=True)
class DocumentPage:
    """A page of a client's documents, and where the next page starts."""

    documents: list[UploadSummary]
    # Given as `after` for the next page; None on the last page.
    next_after: UUID | None


@dataclass(frozen=True)
class ClauseAnalytics:
    """How many of a client's answered contracts contain each clause type."""

    contracts: int
    clauses: list[ClauseCount]


@router.post(
    "/documents",
    status_code=status.HTTP_202_ACCEPTED,
    responses={200: {"description": "The same file was uploaded before"}},
)
def upload_document(
    response: Response,
    client_id: ClientId,
    reached: Reached,
    file: UploadFile,
    force: bool = False,
) -> Upload:
    """Takes a PDF and queues it, answering at once with its job's state.

    The same file again answers with what is stored for it and queues nothing,
    unless `force`.
    """
    pdf = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(pdf) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status.HTTP_413_CONTENT_TOO_LARGE,
            f"A PDF of at most {MAX_UPLOAD_BYTES // (1024 * 1024)} MB is taken.",
        )
    try:
        pages = count_pages(pdf)
        if pages > MAX_PAGES:
            raise HTTPException(
                status.HTTP_413_CONTENT_TOO_LARGE,
                f"A PDF of at most {MAX_PAGES} pages is taken; this has {pages}.",
            )
        parser, text_page_share = choose_parser(pdf)
    except pypdfium2.PdfiumError as error:
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "The file does not open as a PDF."
        ) from error
    file_name = (file.filename or "upload.pdf")[:MAX_FILE_NAME]
    with reached.pool.connection() as connection:
        try:
            document_id, queued = add_upload(
                connection,
                reached.s3_client,
                reached.bucket,
                client_id,
                pdf,
                file_name,
                parser,
                text_page_share,
                force,
            )
        except NoServiceRunError as error:
            raise HTTPException(
                status.HTTP_503_SERVICE_UNAVAILABLE,
                "Uploads are not taken now: no service run is open.",
            ) from error
        except DayLimitError as error:
            raise HTTPException(
                status.HTTP_429_TOO_MANY_REQUESTS,
                "The daily upload limit is reached.",
                headers={"Retry-After": retry_after(error.wait.total_seconds())},
            ) from error
        upload = read_upload(connection, client_id, document_id)
    # Written just above, in this client's name.
    assert upload is not None
    if queued:
        response.headers["Location"] = f"/v1/documents/{document_id}"
    else:
        response.status_code = status.HTTP_200_OK
    return upload


@router.get("/documents/{document_id}")
def get_document(document_id: UUID, client_id: ClientId, reached: Reached) -> Upload:
    """The document's job state, and its record and flagged fields once answered.

    Another client's document is not found, as if it did not exist, so no
    client learns which ids are real.
    """
    with reached.pool.connection() as connection:
        upload = read_upload(connection, client_id, document_id)
    if upload is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such document.")
    return upload


@router.get(
    "/documents/{document_id}/pdf",
    response_class=Response,
    responses={200: {"content": {"application/pdf": {}}}},
)
def get_pdf(document_id: UUID, client_id: ClientId, reached: Reached) -> Response:
    """The PDF the client uploaded, as stored. Another client's is not found."""
    with reached.pool.connection() as connection:
        pdf = read_pdf(
            connection, reached.s3_client, reached.bucket, client_id, document_id
        )
    if pdf is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such document.")
    # A contract is confidential: no shared cache keeps it, and once deleted it
    # is not served again from the browser's.
    headers = {
        "Cache-Control": "private, no-store",
        "X-Content-Type-Options": "nosniff",
    }
    return Response(pdf, media_type="application/pdf", headers=headers)


@router.post("/documents/{document_id}/retry", status_code=status.HTTP_202_ACCEPTED)
def retry_document(document_id: UUID, client_id: ClientId, reached: Reached) -> Upload:
    """Queues a document whose job failed again. It is not counted as an upload."""
    with reached.pool.connection() as connection:
        try:
            found = retry_upload(connection, client_id, document_id)
        except NoServiceRunError as error:
            raise HTTPException(
                status.HTTP_503_SERVICE_UNAVAILABLE,
                "Nothing is queued now: no service run is open.",
            ) from error
        except NotFailedError as error:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                "Only a document whose job failed can be sent again.",
            ) from error
        upload = read_upload(connection, client_id, document_id)
    if not found or upload is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such document.")
    return upload


@router.patch("/documents/{document_id}/fields/{field_name}")
def correct_field(
    document_id: UUID,
    field_name: str,
    correction: Correction,
    client_id: ClientId,
    reached: Reached,
) -> Upload:
    """Stores a reviewer's value for one field, and returns the record with it.

    The model's answer is kept apart. A record sent to review is reviewed once
    each of its flagged fields is corrected or confirmed.
    """
    if field_name not in ContractRecord.model_fields:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, f"No field is named {field_name}."
        )
    try:
        value = checked_value(field_name, correction.value)
    except ValidationError as error:
        problem = error.errors()[0]["msg"]
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"Not a value for {field_name}: {problem}.",
        ) from error
    with reached.pool.connection() as connection:
        try:
            found = add_correction(
                connection, client_id, document_id, field_name, value
            )
        except NoRecordError as error:
            raise HTTPException(
                status.HTTP_409_CONFLICT, "The document has no record to correct yet."
            ) from error
        upload = read_upload(connection, client_id, document_id)
    if not found or upload is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such document.")
    return upload


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: UUID, client_id: ClientId, reached: Reached) -> None:
    """Deletes the document and everything made from it, unless a worker has it now."""
    with reached.pool.connection() as connection:
        try:
            found = delete_upload(
                connection, reached.s3_client, reached.bucket, client_id, document_id
            )
        except JobRunningError as error:
            raise HTTPException(
                status.HTTP_409_CONFLICT,
                "A worker is answering the document; ask again once it is done.",
            ) from error
    if not found:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such document.")


@router.get("/documents")
def list_documents(
    client_id: ClientId,
    reached: Reached,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    after: UUID | None = None,
    governing_law: str | None = None,
    clause: str | None = None,
    expiring_before: date | None = None,
    party: str | None = None,
    record_status: Annotated[
        Literal["valid", "needs_review", "reviewed"] | None, Query(alias="status")
    ] = None,
    state: Literal["queued", "running", "succeeded", "failed"] | None = None,
) -> DocumentPage:
    """A page of the client's documents, newest first, that match every filter given.

    `governing_law` and `party` match a part of the answer, in any case: "new
    york" finds "State of New York". `clause` keeps the records that find it
    present. `status` is the record's, `state` the job's: `failed` lists failures.
    """
    if clause is not None and clause not in CLAUSE_FIELD_NAMES:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, f"No clause type is named {clause}."
        )
    with reached.pool.connection() as connection:
        # One more than asked for, to tell whether there is a next page.
        found = list_uploads(
            connection,
            client_id,
            limit + 1,
            after,
            governing_law,
            clause,
            expiring_before,
            party,
            record_status,
            state,
        )
    page = found[:limit]
    next_after = None
    if len(found) > limit:
        next_after = page[-1].id
    return DocumentPage(documents=page, next_after=next_after)


@router.get("/analytics/clauses")
def clause_analytics(client_id: ClientId, reached: Reached) -> ClauseAnalytics:
    """For each clause type, how many of the client's answered contracts contain it."""
    with reached.pool.connection() as connection:
        contracts, clauses = count_clauses(connection, client_id)
    return ClauseAnalytics(contracts=contracts, clauses=clauses)
