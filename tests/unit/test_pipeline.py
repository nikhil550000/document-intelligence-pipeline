"""Tests for the parts of the pipeline that need no services."""

import json
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

from docintel.extraction.request import build_request
from docintel.pipeline import (
    hash_of_code,
    longest_job,
    longest_reading,
    most_contract_tokens,
    read_run_config,
)


def test_the_longest_job_counts_every_attempt_timing_out_and_every_wait() -> None:
    """Four attempts of 300 s with waits of 10, 20 and 40 s, for each of two answers.

    The second answer is the repair. Each of three parts has both. A minute is
    left to store them.
    """
    config, _ = read_run_config(Path("configs") / "pdfium-deepseek-flash.toml")

    one_answer = 4 * 300 + 10 + 20 + 40
    assert longest_job(config, 1) == timedelta(seconds=2 * one_answer + 60)
    assert longest_job(config, 3) == timedelta(seconds=3 * 2 * one_answer + 60)


def test_a_contract_gets_what_the_window_leaves_beside_the_prompt_and_the_answer() -> (
    None
):
    """The prompt is counted as a request with no contract, at 2.5 bytes a token."""
    config, _ = read_run_config(Path("configs") / "pdfium-deepseek-flash.toml")
    small_window = replace(config, context_window=40_000)
    empty_request = build_request(config.model, config.prompt_version, ())
    prompt_tokens = len(json.dumps(empty_request).encode()) / 2.5

    most = most_contract_tokens(small_window)

    assert most == int(40_000 - prompt_tokens - 16_384)
    # A smaller limit set for measuring wins; a larger one changes nothing.
    assert most_contract_tokens(replace(small_window, max_contract_tokens=8000)) == 8000
    larger = replace(small_window, max_contract_tokens=most + 1)
    assert most_contract_tokens(larger) == most


def write_package(folder: Path, line_ending: str) -> Path:
    """Writes a small package of two files, and its price list, with the line ending."""
    (folder / "storage").mkdir(parents=True)
    (folder / "worker.py").write_bytes(f"a = 1{line_ending}b = 2{line_ending}".encode())
    (folder / "storage" / "jobs.sql").write_bytes(f"SELECT 1;{line_ending}".encode())
    prices_of(folder).write_bytes(f"[a]{line_ending}".encode())
    return folder


def prices_of(package: Path) -> Path:
    """The price list written next to the package."""
    return package.parent / f"{package.name}.toml"


def test_the_hash_of_the_code_is_the_same_with_either_line_ending(
    tmp_path: Path,
) -> None:
    """A checkout on Windows and one on Linux have the same code."""
    unix = write_package(tmp_path / "unix", "\n")
    windows = write_package(tmp_path / "windows", "\r\n")

    unix_hash = hash_of_code(unix, prices_of(unix))
    assert unix_hash == hash_of_code(windows, prices_of(windows))


def test_the_hash_of_the_code_changes_with_any_file_but_not_with_compiled_files(
    tmp_path: Path,
) -> None:
    """Python's compiled files differ by machine, so they are left out."""
    package = write_package(tmp_path / "package", "\n")
    prices = prices_of(package)
    before = hash_of_code(package, prices)

    (package / "__pycache__").mkdir()
    (package / "__pycache__" / "worker.cpython-313.pyc").write_bytes(b"\x00\x01")
    assert hash_of_code(package, prices) == before

    (package / "storage" / "jobs.sql").write_bytes(b"SELECT 2;\n")
    assert hash_of_code(package, prices) != before


def test_the_hash_changes_with_the_price_list(tmp_path: Path) -> None:
    """A worker without a model's price must not take that model's run."""
    package = write_package(tmp_path / "package", "\n")
    before = hash_of_code(package, prices_of(package))

    prices_of(package).write_bytes(b"[a]\n[b]\n")

    assert hash_of_code(package, prices_of(package)) != before


def test_the_longest_reading_grows_with_the_pages_and_is_longer_for_docling() -> None:
    """A minute for the PDF and the text, then a time for each page."""
    assert longest_reading("pdfium", 10) == timedelta(seconds=10 + 60)
    assert longest_reading("docling", 10) == timedelta(seconds=600 + 60)
