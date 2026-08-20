from src.code_processor import process_files
from src.document_chunker import chunk_files
from src.embeddings import embed_document_chunks
from src.metadata import add_metadata_to_chunks
from src.vector_store import (
    add_documents,
    delete_repository,
)


def ingest_repository(
    files: list[dict],
    repository: str = "",
) -> dict:
    """
    Process a repository from GitHub files to ChromaDB.

    Pipeline:

        GitHub files
            ↓
        Process files
            ↓
        Chunk code
            ↓
        Add metadata
            ↓
        Generate embeddings
            ↓
        Store in ChromaDB
    """

    if not repository:

        raise ValueError(
            "repository is required for ingestion."
        )

    # -----------------------------------------------------
    # Step 1: Remove previous version
    # -----------------------------------------------------

    deleted_count = delete_repository(
        repository
    )

    # -----------------------------------------------------
    # Step 2: Read and clean source files
    # -----------------------------------------------------

    processed_files = process_files(
        files
    )

    # -----------------------------------------------------
    # Step 3: Split source code
    # -----------------------------------------------------

    chunks = chunk_files(
        processed_files
    )

    # -----------------------------------------------------
    # Step 4: Add metadata
    # -----------------------------------------------------

    documents = add_metadata_to_chunks(
        chunks,
        repository=repository,
    )

    # -----------------------------------------------------
    # Step 5: Generate embeddings
    # -----------------------------------------------------

    embedded_documents = (
        embed_document_chunks(
            documents
        )
    )

    # -----------------------------------------------------
    # Step 6: Store in ChromaDB
    # -----------------------------------------------------

    stored_count = add_documents(
        embedded_documents
    )

    return {
        "deleted_previous_chunks": (
            deleted_count
        ),
        "processed_files": (
            len(processed_files)
        ),
        "chunks": len(chunks),
        "documents": len(documents),
        "stored_documents": stored_count,
    }