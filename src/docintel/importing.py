"""Sending a folder of PDFs through the API, as any client does, and what came of each.

The server knows a client's files by their content, so sending a folder again
queues nothing for a file already sent: the import is incremental without any
list kept here, which would go stale when a document is deleted elsewhere.
"""

import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

import httpx2

# The per-minute limit frees a request within a minute. A longer wait is the
# daily limit's, so the file is left for a later import instead.
LONGEST_WAIT_SECONDS = 60


class KeyRefusedError(Exception):
    """The API refused the key, so every other file would be refused too."""


@dataclass(frozen=True)
class Submission:
    """One file sent, and what came of it.

    `outcome` is "new" (a job queued), "reused" (the same bytes were sent
    before), "rejected" (the file itself is refused, so sending it again changes
    nothing) or "unresolved" (it did not get through: import again).
    """

    path: Path
    outcome: str
    document_id: str | None
    reason: str | None


def pdfs_in(folder: Path) -> list[Path]:
    """Every PDF in the folder and its subfolders, in name order."""
    found = []
    for path in folder.rglob("*"):
        if path.is_file() and path.suffix.lower() == ".pdf":
            found.append(path)
    return sorted(found)


def reason_of(response: httpx2.Response) -> str:
    """The API's reason for a refusal, in words."""
    try:
        detail = response.json().get("detail")
    except ValueError:
        detail = None
    if isinstance(detail, str):
        return detail
    return f"The service did not answer ({response.status_code})."


def submit(
    http: httpx2.Client, path: Path, sleep: Callable[[float], None] = time.sleep
) -> Submission:
    """Sends one PDF, waiting out the per-minute limit, and says what came of it.

    Raises:
        KeyRefusedError: The API refused the key.
    """
    while True:
        try:
            with path.open("rb") as pdf:
                files = {"file": (path.name, pdf, "application/pdf")}
                response = http.post("/v1/documents", files=files)
        except httpx2.TransportError as error:
            return Submission(path, "unresolved", None, f"No answer: {error}.")
        if response.status_code == 202:
            return Submission(path, "new", response.json()["id"], None)
        if response.status_code == 200:
            return Submission(path, "reused", response.json()["id"], None)
        if response.status_code == 401:
            raise KeyRefusedError(reason_of(response))
        wait = float(response.headers.get("Retry-After", "inf"))
        if response.status_code == 429 and wait <= LONGEST_WAIT_SECONDS:
            sleep(wait)
            continue
        # A limit, no service run open, or the server's own failure can pass.
        if response.status_code == 429 or response.status_code >= 500:
            return Submission(path, "unresolved", None, reason_of(response))
        return Submission(path, "rejected", None, reason_of(response))


def import_folder(
    http: httpx2.Client,
    folder: Path,
    sleep: Callable[[float], None] = time.sleep,
) -> Iterator[Submission]:
    """Sends every PDF of the folder, one at a time, giving what came of each.

    Raises:
        KeyRefusedError: The API refused the key.
    """
    for path in pdfs_in(folder):
        yield submit(http, path, sleep)


@dataclass(frozen=True)
class ImportTotals:
    """Files sent, counted apart from the documents and jobs they came to."""

    files: int
    # By outcome: new, reused, rejected, unresolved.
    outcomes: dict[str, int]
    # Two copies of one PDF are two files and one document.
    documents: int
    jobs_queued: int


def count_submissions(submissions: list[Submission]) -> ImportTotals:
    """Adds up an import."""
    outcomes = dict.fromkeys(["new", "reused", "rejected", "unresolved"], 0)
    documents = set()
    for submission in submissions:
        outcomes[submission.outcome] += 1
        if submission.document_id is not None:
            documents.add(submission.document_id)
    return ImportTotals(
        files=len(submissions),
        outcomes=outcomes,
        documents=len(documents),
        jobs_queued=outcomes["new"],
    )
