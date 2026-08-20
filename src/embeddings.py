from sentence_transformers import SentenceTransformer


# =========================================================
# Embedding configuration
# =========================================================

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"


# =========================================================
# Load embedding model
# =========================================================

_model = None


def get_embedding_model() -> SentenceTransformer:
    """
    Load and return the local embedding model.

    The model is loaded only once and then reused.
    """

    global _model

    if _model is None:

        _model = SentenceTransformer(
            EMBEDDING_MODEL_NAME
        )

    return _model


# =========================================================
# Generate one embedding
# =========================================================

def embed_text(
    text: str,
) -> list[float]:
    """
    Convert one piece of text into an embedding vector.
    """

    if not text.strip():

        return []

    model = get_embedding_model()

    embedding = model.encode(
        text,
        normalize_embeddings=True,
    )

    return embedding.tolist()


# =========================================================
# Generate multiple embeddings
# =========================================================

def embed_documents(
    texts: list[str],
) -> list[list[float]]:
    """
    Convert multiple document chunks into embedding
    vectors.
    """

    if not texts:

        return []

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    return embeddings.tolist()

def embed_document_chunks(
    documents: list[dict],
) -> list[dict]:
    """
    Generate embeddings for RepoMind documents.

    Each document is expected to contain:

        {
            "content": "...",
            "metadata": {...}
        }

    Returns the same documents with an additional
    "embedding" field.
    """

    if not documents:

        return []

    texts = [
        document["content"]
        for document in documents
    ]

    embeddings = embed_documents(
        texts
    )

    embedded_documents = []

    for document, embedding in zip(
        documents,
        embeddings,
    ):

        embedded_documents.append(
            {
                "content": document["content"],
                "metadata": document["metadata"],
                "embedding": embedding,
            }
        )

    return embedded_documents