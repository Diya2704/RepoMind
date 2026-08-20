from src.github_loader import (
    get_repository_info,
    get_supported_files,
)

from src.ingestion import ingest_repository

from src.retriever import retrieve_context


REPOSITORY_URL = (
    "https://github.com/pallets/flask"
)


print("1. Getting repository information...")

repository_info = get_repository_info(
    REPOSITORY_URL
)

print(
    "Repository:",
    repository_info["full_name"],
)


print("2. Getting supported files...")

files = get_supported_files(
    REPOSITORY_URL
)

print(
    "Supported files:",
    len(files),
)


print("3. Ingesting repository...")

result = ingest_repository(
    files,
    repository=repository_info["full_name"],
)

print(
    "Ingestion result:",
    result,
)


print("4. Testing retrieval...")

retrieval = retrieve_context(
    question=(
        "Where is the Flask application "
        "created?"
    ),
    repository=repository_info["full_name"],
    n_results=5,
)

print(
    "Retrieved chunks:",
    retrieval["count"],
)


print("\n===== RETRIEVED CONTEXT =====\n")

print(
    retrieval["context"]
)