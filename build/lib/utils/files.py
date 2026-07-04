"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : utils/files.py
Purpose     : File system helper functions

Provides reusable file validation utilities.

Utilities never print to the terminal.
Utilities return values or raise custom exceptions.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from pathlib import Path

from config.constants import SUPPORTED_EXTENSIONS
from core.exceptions import (
    InvalidExcelFileError,
    UnsupportedFileTypeError,
)


def resolve_file(path: str | Path) -> Path:
    """
    Resolve and validate a file path.

    Parameters
    ----------
    path
        File path supplied by the caller.

    Returns
    -------
    Path
        Absolute resolved path.

    Raises
    ------
    InvalidExcelFileError
        If the file does not exist or is not a file.
    """

    file_path = Path(path).expanduser().resolve()

    if not file_path.exists():
        raise InvalidExcelFileError(
            f"File does not exist: {file_path}"
        )

    if not file_path.is_file():
        raise InvalidExcelFileError(
            f"Not a valid file: {file_path}"
        )

    return file_path


def validate_extension(path: str | Path) -> Path:
    """
    Validate supported Excel file extension.

    Parameters
    ----------
    path
        Excel file path.

    Returns
    -------
    Path
        Validated path.

    Raises
    ------
    UnsupportedFileTypeError
        If the extension is not supported.
    """

    file_path = resolve_file(path)

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))

        raise UnsupportedFileTypeError(
            f"Unsupported file type '{extension}'. "
            f"Supported: {supported}"
        )

    return file_path


def ensure_readable(path: str | Path) -> Path:
    """
    Ensure a file is readable.

    Parameters
    ----------
    path
        Excel file path.

    Returns
    -------
    Path
        Validated readable path.

    Raises
    ------
    InvalidExcelFileError
        If the file cannot be read.
    """

    file_path = validate_extension(path)

    try:
        with file_path.open("rb"):
            pass
    except OSError as exc:
        raise InvalidExcelFileError(
            f"Cannot read file: {file_path}"
        ) from exc

    return file_path
