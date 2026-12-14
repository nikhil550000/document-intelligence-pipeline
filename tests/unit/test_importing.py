"""Tests for sending a folder through the API, with the API's answers made up."""

from pathlib import Path

import httpx2
import pytest

from docintel.importing import KeyRefusedError, import_folder, submit


def client_answering(answers: list[httpx2.Response]) -> httpx2.Client:
    """A client whose requests get these answers, in turn."""
    left = iter(answers)
    return httpx2.Client(
        base_url="http://api", transport=httpx2.MockTransport(lambda _: next(left))
    )


def test_the_per_minute_limit_is_waited_out_and_the_file_sent_again(
    tmp_path: Path,
) -> None:
    """A short Retry-After is waited for; the file then goes through."""
    pdf = tmp_path / "a.pdf"
    pdf.write_bytes(b"%PDF")
    waits: list[float] = []
    http = client_answering(
        [
            httpx2.Response(429, headers={"Retry-After": "7"}, json={"detail": "x"}),
            httpx2.Response(202, json={"id": "document-1"}),
        ]
    )

    submission = submit(http, pdf, waits.append)

    assert waits == [7.0]
    assert submission.outcome == "new"
    assert submission.document_id == "document-1"


def test_the_daily_limit_leaves_the_file_unresolved(tmp_path: Path) -> None:
    """A wait of hours is not waited for: the file is left for a later import."""
    pdf = tmp_path / "a.pdf"
    pdf.write_bytes(b"%PDF")
    waits: list[float] = []
    refusal = {"detail": "The daily upload limit is reached."}
    http = client_answering(
        [httpx2.Response(429, headers={"Retry-After": "7200"}, json=refusal)]
    )

    submission = submit(http, pdf, waits.append)

    assert waits == []
    assert submission.outcome == "unresolved"
    assert submission.reason == "The daily upload limit is reached."


def test_a_refused_key_stops_the_import(tmp_path: Path) -> None:
    """Every other file would be refused too, so nothing more is sent."""
    for name in ["a.pdf", "b.pdf"]:
        (tmp_path / name).write_bytes(b"%PDF")
    http = client_answering([httpx2.Response(401, json={"detail": "Unknown key."})])

    with pytest.raises(KeyRefusedError):
        list(import_folder(http, tmp_path))
