"""
Utilities for handling chunk files and ordering
"""

import os
import re
from glob import glob
from pathlib import Path


def get_chunk_number(filename: str) -> int:
    """
    Extract chunk number from filename.

    Args:
        filename: Chunk filename (e.g., "doc_chunk_5.json")

    Returns:
        int: Chunk number, or -1 if not found
    """
    match = re.search(r"_chunk_(\d+)", filename)
    return int(match.group(1)) if match else -1


def get_ordered_chunk_files(
    document_name: str | None = None,
    chunk_dir: str = "tmp/chunks",
    pattern: str = "*_chunk_*.json",
) -> list[str]:
    """
    Get all chunk files for a document, sorted numerically by chunk number.

    Args:
        document_name: Base name of the document (optional, filters if provided)
        chunk_dir: Directory containing chunk files
        pattern: Glob pattern for chunk files

    Returns:
        list[str]: Sorted list of chunk file paths
    """
    chunk_path = Path(chunk_dir)
    chunk_files = glob(str(chunk_path / pattern))

    # Filter for specific document if provided
    if document_name:
        chunk_files = [f for f in chunk_files if document_name in f]

    # Sort numerically by chunk number
    chunk_files.sort(key=get_chunk_number)

    return chunk_files


def verify_chunk_continuity(chunk_files: list[str]) -> tuple[bool, list[int]]:
    """
    Verify chunks are continuous (no gaps).

    Args:
        chunk_files: List of chunk file paths

    Returns:
        tuple[bool, list[int]]: (is_continuous, missing_chunks)
    """
    numbers = []
    for f in chunk_files:
        num = get_chunk_number(f)
        if num >= 0:
            numbers.append(num)

    if not numbers:
        return True, []

    numbers.sort()
    expected = set(range(numbers[0], numbers[-1] + 1))
    actual = set(numbers)
    missing = sorted(expected - actual)

    return len(missing) == 0, missing


def get_chunk_range(chunk_files: list[str]) -> tuple[int, int]:
    """
    Get the range of chunk numbers.

    Args:
        chunk_files: List of chunk file paths

    Returns:
        tuple[int, int]: (min_chunk, max_chunk)
    """
    numbers = [get_chunk_number(f) for f in chunk_files]
    numbers = [n for n in numbers if n >= 0]

    if not numbers:
        return 0, 0

    return min(numbers), max(numbers)
