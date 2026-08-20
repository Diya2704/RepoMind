from pathlib import Path
from typing import Any

import chromadb

from config import CHROMA_DIR


# =========================================================
# ChromaDB configuration
# =========================================================

COLLECTION_NAME = "repomind_code"


# =========================================================
# ChromaDB client
# =========================================================

def get_chroma_client():
    """
    Create and return the persistent ChromaDB client.

    The database is stored locally in:

        data/chroma/
    """

    Path(CHROMA_DIR).mkdir(
        parents=True,
        exist_ok=True,
    )

    return chromadb.PersistentClient(
        path=str(CHROMA_DIR)
    )


# =========================================================
# Collection
# =========================================================

def get_collection():
    """
    Get or create the RepoMind ChromaDB collection.
    """

    client = get_chroma_client()

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "description": (
                "RepoMind source code embeddings"
            )
        },
    )


# =========================================================
# Document ID
# =========================================================

def create_document_id(
    metadata: dict[str, Any],
) -> str:
    """
    Create a stable unique ID for a code chunk.

    The repository is included so two different
    repositories can contain files with the same name.
    """

    repository = metadata.get(
        "repository",
        "unknown",
    )

    file_path = metadata.get(
        "file_path",
        "unknown",
    )

    chunk_index = metadata.get(
        "chunk_index",
        0,
    )

    safe_repository = (
        repository
        .replace("/", "_")
        .replace("\\", "_")
        .replace(" ", "_")
    )

    safe_path = (
        file_path
        .replace("/", "_")
        .replace("\\", "_")
        .replace(" ", "_")
    )

    return (
        f"{safe_repository}"
        f"__{safe_path}"
        f"__chunk_{chunk_index}"
    )


# =========================================================
# Delete repository
# =========================================================

def delete_repository(
    repository_name: str,
) -> int:
    """
    Delete all chunks belonging to a repository.

    Returns the number of deleted documents.
    """

    if not repository_name:
        return 0

    collection = get_collection()

    results = collection.get(
        where={
            "repository": repository_name
        }
    )

    ids = results.get(
        "ids",
        [],
    )

    if not ids:
        return 0

    collection.delete(
        ids=ids
    )

    return len(ids)


# =========================================================
# Store documents
# =========================================================

def add_documents(
    documents: list[dict[str, Any]],
) -> int:
    """
    Store embedded documents in ChromaDB.

    Each document must contain:

        {
            "content": "...",
            "metadata": {...},
            "embedding": [...]
        }
    """

    if not documents:
        return 0

    collection = get_collection()

    ids = []
    contents = []
    metadatas = []
    embeddings = []

    for document in documents:

        content = document.get(
            "content",
            "",
        )

        metadata = document.get(
            "metadata",
            {},
        )

        embedding = document.get(
            "embedding"
        )

        if not content:
            continue

        if not embedding:
            continue

        document_id = create_document_id(
            metadata
        )

        ids.append(
            document_id
        )

        contents.append(
            content
        )

        metadatas.append(
            metadata
        )

        embeddings.append(
            embedding
        )

    if not ids:
        return 0

    collection.upsert(
        ids=ids,
        documents=contents,
        metadatas=metadatas,
        embeddings=embeddings,
    )

    return len(ids)


# =========================================================
# Search documents
# =========================================================

def search_documents(
    query_embedding: list[float],
    n_results: int = 5,
    project: str | None = None,
    repository: str | None = None,
) -> dict:
    """
    Search ChromaDB using a query embedding.

    Repository filtering is supported.

    Project filtering can optionally be applied too.
    """

    collection = get_collection()

    # -----------------------------------------------------
    # Build metadata filters
    # -----------------------------------------------------

    filters = []

    if repository:

        filters.append(
            {
                "repository": repository
            }
        )

    if project:

        filters.append(
            {
                "project": project
            }
        )

    where = None

    if len(filters) == 1:

        where = filters[0]

    elif len(filters) > 1:

        where = {
            "$and": filters
        }

    # -----------------------------------------------------
    # Avoid asking for more results than exist.
    # -----------------------------------------------------

    if where:

        filtered_count = len(
            collection.get(
                where=where,
                include=[],
            ).get(
                "ids",
                [],
            )
        )

    else:

        filtered_count = (
            collection.count()
        )

    if filtered_count == 0:

        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]],
            "ids": [[]],
        }

    n_results = min(
        n_results,
        filtered_count,
    )

    # -----------------------------------------------------
    # Search
    # -----------------------------------------------------

    if where:

        return collection.query(
            query_embeddings=[
                query_embedding
            ],
            n_results=n_results,
            where=where,
        )

    return collection.query(
        query_embeddings=[
            query_embedding
        ],
        n_results=n_results,
    )


# =========================================================
# Collection statistics
# =========================================================

def get_collection_count() -> int:
    """
    Return the total number of stored chunks.
    """

    collection = get_collection()

    return collection.count()


# =========================================================
# Repository statistics
# =========================================================

def get_repository_count(
    repository_name: str,
) -> int:
    """
    Return the number of chunks belonging to a
    particular repository.
    """

    if not repository_name:
        return 0

    collection = get_collection()

    results = collection.get(
        where={
            "repository": repository_name
        }
    )

    return len(
        results.get(
            "ids",
            [],
        )
    )


# =========================================================
# Clear the complete collection
# =========================================================

def clear_collection() -> None:
    """
    Delete the entire RepoMind ChromaDB collection.

    Useful during development.
    """

    client = get_chroma_client()

    try:

        client.delete_collection(
            name=COLLECTION_NAME
        )

    except Exception:

        # Collection may not exist.
        pass