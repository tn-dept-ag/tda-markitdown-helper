from __future__ import annotations

import os
import tempfile
import zipfile
from collections.abc import Iterable
from pathlib import Path

from markitdown import MarkItDown

# Guards against zip-bomb style uploads: MarkItDown's ZipConverter reads every
# archive member fully into memory with no built-in size or entry limits.
MAX_ZIP_ENTRIES = 2_000
MAX_ZIP_UNCOMPRESSED_BYTES = 500 * 1024 * 1024  # 500 MB

SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".pptx",
    ".xlsx",
    ".xls",
    ".html",
    ".htm",
    ".csv",
    ".txt",
    ".md",
    ".json",
    ".jsonl",
    ".epub",
    ".zip",
}


def is_supported_file(path: Path) -> bool:
    return path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS


def iter_supported_files(paths: Iterable[Path], recursive: bool = False) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_file():
            if is_supported_file(path):
                files.append(path)
            continue

        if path.is_dir():
            pattern = "**/*" if recursive else "*"
            for candidate in sorted(path.glob(pattern)):
                if is_supported_file(candidate):
                    files.append(candidate)
    return files


def check_zip_safety(path: Path) -> None:
    """Reject zip archives whose contents could exhaust memory during conversion."""

    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if len(infos) > MAX_ZIP_ENTRIES:
            raise ValueError(
                f"Zip file has too many entries ({len(infos)} > {MAX_ZIP_ENTRIES})."
            )

        total_uncompressed = sum(info.file_size for info in infos)
        if total_uncompressed > MAX_ZIP_UNCOMPRESSED_BYTES:
            raise ValueError(
                f"Zip file's uncompressed contents ({total_uncompressed:,} bytes) "
                f"exceed the {MAX_ZIP_UNCOMPRESSED_BYTES:,} byte limit."
            )


def convert_path(path: Path, converter: MarkItDown | None = None) -> str:
    if path.suffix.lower() == ".zip":
        check_zip_safety(path)

    md = converter or MarkItDown()
    result = md.convert_local(str(path))
    return result.text_content or ""


def convert_bytes(filename: str, data: bytes, converter: MarkItDown | None = None) -> str:
    suffix = Path(filename).suffix or ".bin"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(data)
        tmp_path = Path(tmp.name)

    try:
        return convert_path(tmp_path, converter=converter)
    finally:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass

