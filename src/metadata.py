from pathlib import PurePosixPath

from src.repository_analyzer import detect_language


# =========================================================
# File name
# =========================================================

def get_file_name(
    file_path: str,
) -> str:
    """
    Get the filename from a repository path.
    """

    return PurePosixPath(
        file_path
    ).name


# =========================================================
# Project name
# =========================================================

def get_project_name(
    file_path: str,
) -> str:
    """
    Determine the project associated with a file.

    Example:

        backend/auth.py
        ↓
        backend

    Root-level files belong to:

        Repository Root
    """

    parts = PurePosixPath(
        file_path
    ).parts

    if len(parts) == 1:

        return "Repository Root"

    return parts[0]


# =========================================================
# Build metadata
# =========================================================

def build_metadata(
    file_path: str,
    chunk_index: int = 0,
    total_chunks: int = 1,
    repository: str = "",
) -> dict:
    """
    Build metadata for one code chunk.
    """

    file_name = get_file_name(
        file_path
    )

    project = get_project_name(
        file_path
    )

    language = detect_language(
        file_path
    )

    return {
        "repository": repository,
        "file_path": file_path,
        "file_name": file_name,
        "project": project,
        "language": language,
        "chunk_index": chunk_index,
        "total_chunks": total_chunks,
    }


# =========================================================
# Add metadata to one chunk
# =========================================================

def add_metadata_to_chunk(
    chunk: dict,
    repository: str = "",
) -> dict:
    """
    Add repository metadata to one chunk.
    """

    file_path = chunk.get(
        "path",
        "",
    )

    metadata = build_metadata(
        file_path=file_path,
        chunk_index=chunk.get(
            "chunk_index",
            0,
        ),
        total_chunks=chunk.get(
            "total_chunks",
            1,
        ),
        repository=repository,
    )

    return {
        "content": chunk.get(
            "content",
            "",
        ),
        "metadata": metadata,
    }


# =========================================================
# Add metadata to all chunks
# =========================================================

def add_metadata_to_chunks(
    chunks: list[dict],
    repository: str = "",
) -> list[dict]:
    """
    Add metadata to every code chunk.
    """

    documents = []

    for chunk in chunks:

        document = add_metadata_to_chunk(
            chunk,
            repository=repository,
        )

        documents.append(
            document
        )

    return documents