from typing import Any


# =========================================================
# Chunk configuration
# =========================================================

DEFAULT_CHUNK_SIZE = 1500

DEFAULT_CHUNK_OVERLAP = 200


# =========================================================
# Split text into chunks
# =========================================================

def split_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """
    Split text into overlapping chunks.

    Example:

        Chunk 1
        ├───────────────┤
                 Chunk 2
                 ├───────────────┤
                          Chunk 3

    The overlap helps preserve context between chunks.
    """

    if not text:

        return []

    if chunk_size <= 0:

        raise ValueError(
            "chunk_size must be greater than 0."
        )

    if chunk_overlap < 0:

        raise ValueError(
            "chunk_overlap cannot be negative."
        )

    if chunk_overlap >= chunk_size:

        raise ValueError(
            "chunk_overlap must be smaller than "
            "chunk_size."
        )

    # -----------------------------------------------------
    # Short text does not need splitting.
    # -----------------------------------------------------

    if len(text) <= chunk_size:

        return [text]

    chunks = []

    start = 0

    text_length = len(text)

    # -----------------------------------------------------
    # Create overlapping chunks
    # -----------------------------------------------------

    while start < text_length:

        end = min(
            start + chunk_size,
            text_length,
        )

        chunk = text[
            start:end
        ].strip()

        if chunk:

            chunks.append(
                chunk
            )

        # Move forward while keeping overlap.
        start = (
            end - chunk_overlap
        )

        # Prevent an infinite loop.
        if start <= 0:

            start = end

    return chunks


# =========================================================
# Prefer natural code boundaries
# =========================================================

def split_code(
    content: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """
    Split source code while trying to preserve natural
    line boundaries.

    This is intentionally a simple MVP implementation.

    We are NOT using AST or Tree-sitter yet.
    """

    if not content:

        return []

    if len(content) <= chunk_size:

        return [content]

    lines = content.splitlines(
        keepends=True
    )

    chunks = []

    current_chunk = ""

    for line in lines:

        # -------------------------------------------------
        # If adding the next line stays within the limit,
        # keep building the current chunk.
        # -------------------------------------------------

        if (
            len(current_chunk) + len(line)
            <= chunk_size
        ):

            current_chunk += line

            continue

        # -------------------------------------------------
        # Current chunk is full.
        # -------------------------------------------------

        if current_chunk.strip():

            chunks.append(
                current_chunk.strip()
            )

        # -------------------------------------------------
        # Build overlap from the end of the previous chunk.
        # -------------------------------------------------

        overlap_text = (
            current_chunk[
                -chunk_overlap:
            ]
            if chunk_overlap > 0
            else ""
        )

        current_chunk = (
            overlap_text + line
        )

        # -------------------------------------------------
        # Extremely long individual line.
        # -------------------------------------------------

        if len(current_chunk) > chunk_size:

            long_line_chunks = split_text(
                current_chunk,
                chunk_size,
                chunk_overlap,
            )

            chunks.extend(
                long_line_chunks[
                    :-1
                ]
            )

            current_chunk = (
                long_line_chunks[-1]
                if long_line_chunks
                else ""
            )

    # -----------------------------------------------------
    # Add final chunk.
    # -----------------------------------------------------

    if current_chunk.strip():

        chunks.append(
            current_chunk.strip()
        )

    return chunks


# =========================================================
# Chunk one processed file
# =========================================================

def chunk_file(
    processed_file: dict[str, Any],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
    """
    Convert one processed repository file into chunks.

    Input:

        {
            "path": "backend/auth.py",
            "content": "...",
            "size": 5000,
            "sha": "..."
        }

    Output:

        [
            {
                "path": "backend/auth.py",
                "content": "...",
                "chunk_index": 0
            },
            ...
        ]
    """

    content = processed_file.get(
        "content",
        "",
    )

    if not content:

        return []

    chunks = split_code(
        content,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    chunked_files = []

    for index, chunk in enumerate(
        chunks
    ):

        chunked_files.append(
            {
                "path": processed_file.get(
                    "path",
                    "",
                ),
                "content": chunk,
                "chunk_index": index,
                "total_chunks": len(
                    chunks
                ),
                "size": processed_file.get(
                    "size",
                    0,
                ),
                "sha": processed_file.get(
                    "sha"
                ),
            }
        )

    return chunked_files


# =========================================================
# Chunk multiple files
# =========================================================

def chunk_files(
    processed_files: list[dict[str, Any]],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
    """
    Convert multiple processed repository files
    into chunks.
    """

    all_chunks = []

    for processed_file in (
        processed_files
    ):

        file_chunks = chunk_file(
            processed_file,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        all_chunks.extend(
            file_chunks
        )

    return all_chunks