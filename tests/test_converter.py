from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import converter
from converter import (
    convert_bytes,
    convert_path,
    is_supported_file,
    iter_supported_files,
)

SAMPLES_DIR = Path(__file__).resolve().parent.parent / "samples"


def test_is_supported_file_accepts_known_extension() -> None:
    assert is_supported_file(SAMPLES_DIR / "example.txt")


def test_is_supported_file_rejects_unknown_extension(tmp_path: Path) -> None:
    unsupported = tmp_path / "notes.xyz"
    unsupported.write_text("hello")
    assert not is_supported_file(unsupported)


def test_iter_supported_files_filters_by_extension(tmp_path: Path) -> None:
    (tmp_path / "keep.txt").write_text("keep")
    (tmp_path / "skip.xyz").write_text("skip")

    files = iter_supported_files([tmp_path])

    assert [f.name for f in files] == ["keep.txt"]


def test_convert_path_reads_plain_text() -> None:
    markdown = convert_path(SAMPLES_DIR / "example.txt")
    assert "MarkItDown Helper test file" in markdown


def test_convert_bytes_round_trips_plain_text() -> None:
    data = (SAMPLES_DIR / "example.txt").read_bytes()
    markdown = convert_bytes("example.txt", data)
    assert "MarkItDown Helper test file" in markdown


def test_check_zip_safety_rejects_too_many_entries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(converter, "MAX_ZIP_ENTRIES", 1)

    archive_path = tmp_path / "many.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("one.txt", "a")
        archive.writestr("two.txt", "b")

    with pytest.raises(ValueError, match="too many entries"):
        converter.check_zip_safety(archive_path)


def test_check_zip_safety_rejects_oversized_contents(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(converter, "MAX_ZIP_UNCOMPRESSED_BYTES", 10)

    archive_path = tmp_path / "big.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("big.txt", "x" * 1000)

    with pytest.raises(ValueError, match="uncompressed contents"):
        converter.check_zip_safety(archive_path)


def test_convert_path_blocks_unsafe_zip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(converter, "MAX_ZIP_UNCOMPRESSED_BYTES", 10)

    archive_path = tmp_path / "big.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("big.txt", "x" * 1000)

    with pytest.raises(ValueError, match="uncompressed contents"):
        convert_path(archive_path)
