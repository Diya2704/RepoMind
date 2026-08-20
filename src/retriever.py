# from typing import Any

# from src.embeddings import embed_text
# from src.vector_store import search_documents


# # =========================================================
# # Retrieval configuration
# # =========================================================

# DEFAULT_RESULTS = 5

# CANDIDATE_MULTIPLIER = 3


# # =========================================================
# # Path classification
# # =========================================================

# def classify_source(
#     file_path: str,
# ) -> str:
#     """
#     Classify a repository file so that retrieval can
#     prioritize likely implementation code.

#     Categories:

#         source
#         test
#         documentation
#         configuration
#         other
#     """

#     normalized = file_path.replace(
#         "\\",
#         "/",
#     ).lower()

#     filename = normalized.rsplit(
#         "/",
#         1,
#     )[-1]

#     # -----------------------------------------------------
#     # Tests
#     # -----------------------------------------------------

#     if (
#         normalized.startswith("test/")
#         or normalized.startswith("tests/")
#         or "/test/" in normalized
#         or "/tests/" in normalized
#         or filename.startswith("test_")
#         or filename.endswith("_test.py")
#         or filename.endswith(".test.js")
#         or filename.endswith(".test.ts")
#         or filename.endswith(".spec.js")
#         or filename.endswith(".spec.ts")
#     ):

#         return "test"

#     # -----------------------------------------------------
#     # Documentation
#     # -----------------------------------------------------

#     if (
#         filename.startswith("readme")
#         or filename in {
#             "changelog.md",
#             "contributing.md",
#             "license",
#         }
#         or normalized.startswith("docs/")
#         or "/docs/" in normalized
#     ):

#         return "documentation"

#     # -----------------------------------------------------
#     # Configuration
#     # -----------------------------------------------------

#     if filename in {
#         "package.json",
#         "pyproject.toml",
#         "setup.py",
#         "setup.cfg",
#         "requirements.txt",
#         "dockerfile",
#         "docker-compose.yml",
#         "docker-compose.yaml",
#         ".env.example",
#     }:

#         return "configuration"

#     # -----------------------------------------------------
#     # Source
#     # -----------------------------------------------------

#     source_extensions = {
#         ".py",
#         ".js",
#         ".jsx",
#         ".ts",
#         ".tsx",
#         ".java",
#         ".c",
#         ".cpp",
#         ".h",
#         ".hpp",
#         ".go",
#         ".rs",
#         ".rb",
#         ".php",
#         ".cs",
#         ".swift",
#         ".kt",
#         ".kts",
#     }

#     for extension in source_extensions:

#         if filename.endswith(extension):

#             return "source"

#     return "other"


# # =========================================================
# # Retrieval score
# # =========================================================

# def calculate_retrieval_score(
#     distance: float,
#     source_type: str,
# ) -> float:
#     """
#     Convert Chroma distance into a retrieval score and
#     apply a small source-type priority.

#     Lower Chroma distance means greater similarity.

#     We intentionally use modest bonuses so semantic
#     similarity remains the primary signal.
#     """

#     # -----------------------------------------------------
#     # Base similarity
#     # -----------------------------------------------------

#     similarity = 1.0 / (
#         1.0 + max(distance, 0.0)
#     )

#     # -----------------------------------------------------
#     # Source priority
#     # -----------------------------------------------------

#     priority = {
#         "source": 0.12,
#         "test": -0.08,
#         "documentation": -0.03,
#         "configuration": 0.02,
#         "other": 0.0,
#     }.get(
#         source_type,
#         0.0,
#     )

#     return similarity + priority


# # =========================================================
# # Format retrieved chunk
# # =========================================================

# def format_chunk(
#     content: str,
#     metadata: dict[str, Any],
#     source_type: str,
#     score: float,
# ) -> str:
#     """
#     Convert one retrieved chunk into the context format
#     sent to Gemini.
#     """

#     file_path = metadata.get(
#         "file_path",
#         "unknown",
#     )

#     project = metadata.get(
#         "project",
#         "unknown",
#     )

#     chunk_index = metadata.get(
#         "chunk_index",
#         0,
#     )

#     return (
#         f"--- Source ---\n"
#         f"File: {file_path}\n"
#         f"Project: {project}\n"
#         f"Type: {source_type}\n"
#         f"Chunk: {chunk_index}\n"
#         f"\n"
#         f"{content}"
#     )


# # =========================================================
# # Retrieve context
# # =========================================================

# def retrieve_context(
#     question: str,
#     repository: str,
#     project: str | None = None,
#     n_results: int = DEFAULT_RESULTS,
# ) -> dict:
#     """
#     Retrieve the most relevant repository chunks.

#     Retrieval process:

#         Question
#             ↓
#         Query embedding
#             ↓
#         Chroma candidates
#             ↓
#         Source classification
#             ↓
#         Re-ranking
#             ↓
#         Final context
#     """

#     if not question.strip():

#         return {
#             "chunks": [],
#             "context": "",
#             "count": 0,
#         }

#     if not repository.strip():

#         return {
#             "chunks": [],
#             "context": "",
#             "count": 0,
#         }

#     # -----------------------------------------------------
#     # Query embedding
#     # -----------------------------------------------------

#     query_embedding = embed_text(
#         question
#     )

#     # -----------------------------------------------------
#     # Retrieve more candidates than we finally need.
#     #
#     # Example:
#     #
#     # final = 5
#     # candidates = 15
#     # -----------------------------------------------------

#     candidate_count = max(
#         n_results * CANDIDATE_MULTIPLIER,
#         n_results,
#     )

#     results = search_documents(
#         query_embedding=query_embedding,
#         n_results=candidate_count,
#         repository=repository,
#         project=project,
#     )

#     documents = (
#         results.get(
#             "documents",
#             [[]],
#         )[0]
#     )

#     metadatas = (
#         results.get(
#             "metadatas",
#             [[]],
#         )[0]
#     )

#     distances = (
#         results.get(
#             "distances",
#             [[]],
#         )[0]
#     )

#     ids = (
#         results.get(
#             "ids",
#             [[]],
#         )[0]
#     )

#     # -----------------------------------------------------
#     # Build candidates
#     # -----------------------------------------------------

#     candidates = []

#     for index, content in enumerate(
#         documents
#     ):

#         metadata = (
#             metadatas[index]
#             if index < len(metadatas)
#             else {}
#         )

#         distance = (
#             distances[index]
#             if index < len(distances)
#             else 1.0
#         )

#         document_id = (
#             ids[index]
#             if index < len(ids)
#             else ""
#         )

#         file_path = metadata.get(
#             "file_path",
#             "",
#         )

#         source_type = classify_source(
#             file_path
#         )

#         score = calculate_retrieval_score(
#             distance=distance,
#             source_type=source_type,
#         )

#         candidates.append(
#             {
#                 "id": document_id,
#                 "content": content,
#                 "metadata": metadata,
#                 "distance": distance,
#                 "source_type": source_type,
#                 "score": score,
#             }
#         )

#     # -----------------------------------------------------
#     # Sort by final score
#     # -----------------------------------------------------

#     candidates.sort(
#         key=lambda item: item[
#             "score"
#         ],
#         reverse=True,
#     )

# # -----------------------------------------------------
# # Keep only final results
# # -----------------------------------------------------

#     selected = candidates[
#         :n_results
#     ]

#     # -----------------------------------------------------
#     # Build Gemini context
#     # -----------------------------------------------------

#     context_parts = []

#     for candidate in selected:

#         context_parts.append(
#             format_chunk(
#                 content=candidate[
#                     "content"
#                 ],
#                 metadata=candidate[
#                     "metadata"
#                 ],
#                 source_type=candidate[
#                     "source_type"
#                 ],
#                 score=candidate[
#                     "score"
#                 ],
#             )
#         )

#     context = "\n\n".join(
#         context_parts
#     )

#     # -----------------------------------------------------
#     # Return complete retrieval object
#     # -----------------------------------------------------

#     return {
#         "chunks": selected,
#         "context": context,
#         "count": len(selected),
#     }

from typing import Any

from src.embeddings import embed_text
from src.vector_store import search_documents


# =========================================================
# Retrieval configuration
# =========================================================

DEFAULT_RESULTS = 5

CANDIDATE_MULTIPLIER = 3


# =========================================================
# Path classification
# =========================================================

def classify_source(
    file_path: str,
) -> str:
    """
    Classify a repository file.

    Categories:

        source
        test
        documentation
        configuration
        other
    """

    normalized = file_path.replace(
        "\\",
        "/",
    ).lower()

    filename = normalized.rsplit(
        "/",
        1,
    )[-1]

    # -----------------------------------------------------
    # Tests
    # -----------------------------------------------------

    if (
        normalized.startswith("test/")
        or normalized.startswith("tests/")
        or "/test/" in normalized
        or "/tests/" in normalized
        or filename.startswith("test_")
        or filename.endswith("_test.py")
        or filename.endswith(".test.js")
        or filename.endswith(".test.ts")
        or filename.endswith(".spec.js")
        or filename.endswith(".spec.ts")
    ):
        return "test"

    # -----------------------------------------------------
    # Documentation
    # -----------------------------------------------------

    if (
        filename.startswith("readme")
        or filename in {
            "changelog.md",
            "contributing.md",
            "license",
        }
        or normalized.startswith("docs/")
        or "/docs/" in normalized
    ):
        return "documentation"

    # -----------------------------------------------------
    # Configuration
    # -----------------------------------------------------

    if filename in {
        "package.json",
        "pyproject.toml",
        "setup.py",
        "setup.cfg",
        "requirements.txt",
        "dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
        ".env.example",
    }:
        return "configuration"

    # -----------------------------------------------------
    # Source
    # -----------------------------------------------------

    source_extensions = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".java",
        ".c",
        ".cpp",
        ".h",
        ".hpp",
        ".go",
        ".rs",
        ".rb",
        ".php",
        ".cs",
        ".swift",
        ".kt",
        ".kts",
    }

    for extension in source_extensions:

        if filename.endswith(extension):

            return "source"

    return "other"


# =========================================================
# Retrieval score
# =========================================================

def calculate_retrieval_score(
    distance: float,
    source_type: str,
) -> float:
    """
    Convert Chroma distance into a similarity score
    and apply a small source-type priority.
    """

    similarity = 1.0 / (
        1.0 + max(distance, 0.0)
    )

    priority = {
        "source": 0.12,
        "test": -0.08,
        "documentation": -0.03,
        "configuration": 0.02,
        "other": 0.0,
    }.get(
        source_type,
        0.0,
    )

    return similarity + priority


# =========================================================
# Format retrieved chunk
# =========================================================

def format_chunk(
    content: str,
    metadata: dict[str, Any],
    source_type: str,
    score: float,
) -> str:
    """
    Convert one retrieved chunk into context for Gemini.
    """

    file_path = metadata.get(
        "file_path",
        "unknown",
    )

    project = metadata.get(
        "project",
        "unknown",
    )

    chunk_index = metadata.get(
        "chunk_index",
        0,
    )

    return (
        "--- Source ---\n"
        f"File: {file_path}\n"
        f"Project: {project}\n"
        f"Type: {source_type}\n"
        f"Chunk: {chunk_index}\n"
        "\n"
        f"{content}"
    )


# =========================================================
# Select diverse results
# =========================================================

def select_diverse_candidates(
    candidates: list[dict],
    n_results: int,
) -> list[dict]:
    """
    Select strong results while avoiding unnecessary
    duplication from the same file.

    First pass:
        one chunk per file.

    Second pass:
        if there aren't enough unique files,
        fill remaining slots with the next-best chunks.
    """

    selected = []

    seen_files = set()

    # -----------------------------------------------------
    # First pass: one chunk per file
    # -----------------------------------------------------

    for candidate in candidates:

        file_path = candidate[
            "metadata"
        ].get(
            "file_path",
            "",
        )

        if file_path in seen_files:

            continue

        selected.append(
            candidate
        )

        seen_files.add(
            file_path
        )

        if len(selected) >= n_results:

            break

    # -----------------------------------------------------
    # Second pass: fill remaining slots
    # -----------------------------------------------------

    if len(selected) < n_results:

        selected_ids = {
            candidate["id"]
            for candidate in selected
        }

        for candidate in candidates:

            if candidate["id"] in selected_ids:

                continue

            selected.append(
                candidate
            )

            selected_ids.add(
                candidate["id"]
            )

            if len(selected) >= n_results:

                break

    return selected


# =========================================================
# Retrieve context
# =========================================================

def retrieve_context(
    question: str,
    repository: str,
    project: str | None = None,
    n_results: int = DEFAULT_RESULTS,
) -> dict:
    """
    Retrieve the most relevant repository chunks.

    Pipeline:

        Question
            ↓
        Query embedding
            ↓
        ChromaDB candidates
            ↓
        Source classification
            ↓
        Re-ranking
            ↓
        Diversity selection
            ↓
        Final context
    """

    # -----------------------------------------------------
    # Validate question
    # -----------------------------------------------------

    if not question.strip():

        return {
            "chunks": [],
            "context": "",
            "count": 0,
        }

    # -----------------------------------------------------
    # Validate repository
    # -----------------------------------------------------

    if not repository.strip():

        return {
            "chunks": [],
            "context": "",
            "count": 0,
        }

    # -----------------------------------------------------
    # Query embedding
    # -----------------------------------------------------

    query_embedding = embed_text(
        question
    )

    # -----------------------------------------------------
    # Retrieve more candidates than we need.
    #
    # Example:
    #
    # final = 5
    # candidates = 15
    # -----------------------------------------------------

    candidate_count = max(
        n_results * CANDIDATE_MULTIPLIER,
        n_results,
    )

    results = search_documents(
        query_embedding=query_embedding,
        n_results=candidate_count,
        repository=repository,
        project=project,
    )

    # -----------------------------------------------------
    # Extract Chroma results
    # -----------------------------------------------------

    documents = results.get(
        "documents",
        [[]],
    )[0]

    metadatas = results.get(
        "metadatas",
        [[]],
    )[0]

    distances = results.get(
        "distances",
        [[]],
    )[0]

    ids = results.get(
        "ids",
        [[]],
    )[0]

    # -----------------------------------------------------
    # Build candidates
    # -----------------------------------------------------

    candidates = []

    for index, content in enumerate(
        documents
    ):

        metadata = (
            metadatas[index]
            if index < len(metadatas)
            else {}
        )

        distance = (
            distances[index]
            if index < len(distances)
            else 1.0
        )

        document_id = (
            ids[index]
            if index < len(ids)
            else f"candidate_{index}"
        )

        file_path = metadata.get(
            "file_path",
            "",
        )

        source_type = classify_source(
            file_path
        )

        score = calculate_retrieval_score(
            distance=distance,
            source_type=source_type,
        )

        candidates.append(
            {
                "id": document_id,
                "content": content,
                "metadata": metadata,
                "distance": distance,
                "source_type": source_type,
                "score": score,
            }
        )

    # -----------------------------------------------------
    # Sort by score
    # -----------------------------------------------------

    candidates.sort(
        key=lambda item: item[
            "score"
        ],
        reverse=True,
    )

    # -----------------------------------------------------
    # Select diverse results
    # -----------------------------------------------------

    selected = select_diverse_candidates(
        candidates=candidates,
        n_results=n_results,
    )

    # -----------------------------------------------------
    # Build Gemini context
    # -----------------------------------------------------

    context_parts = []

    for candidate in selected:

        context_parts.append(
            format_chunk(
                content=candidate[
                    "content"
                ],
                metadata=candidate[
                    "metadata"
                ],
                source_type=candidate[
                    "source_type"
                ],
                score=candidate[
                    "score"
                ],
            )
        )

    context = "\n\n".join(
        context_parts
    )

    # -----------------------------------------------------
    # Return retrieval result
    # -----------------------------------------------------

    return {
        "chunks": selected,
        "context": context,
        "count": len(selected),
    }