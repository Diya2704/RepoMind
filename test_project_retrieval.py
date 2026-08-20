from src.retriever import retrieve_context


REPOSITORY = "pallets/flask"


print("========================================")
print("TEST 1: Entire Repository")
print("========================================")


result = retrieve_context(
    question=(
        "Where is the Flask application "
        "class defined?"
    ),
    repository=REPOSITORY,
    project=None,
    n_results=5,
)


print(
    "Retrieved:",
    result["count"],
)


for chunk in result["chunks"]:

    metadata = chunk.get(
        "metadata",
        {},
    )

    print(
        "-",
        metadata.get(
            "file_path",
            "unknown",
        ),
    )


print("\n========================================")
print("TEST 2: src Project")
print("========================================")


result = retrieve_context(
    question=(
        "Where is the Flask application "
        "class defined?"
    ),
    repository=REPOSITORY,
    project="src",
    n_results=5,
)


print(
    "Retrieved:",
    result["count"],
)


for chunk in result["chunks"]:

    metadata = chunk.get(
        "metadata",
        {},
    )

    print(
        "-",
        metadata.get(
            "file_path",
            "unknown",
        ),
    )


print("\n========================================")
print("TEST 3: tests Project")
print("========================================")


result = retrieve_context(
    question=(
        "Where is the Flask application "
        "class defined?"
    ),
    repository=REPOSITORY,
    project="tests",
    n_results=5,
)


print(
    "Retrieved:",
    result["count"],
)


for chunk in result["chunks"]:

    metadata = chunk.get(
        "metadata",
        {},
    )

    print(
        "-",
        metadata.get(
            "file_path",
            "unknown",
        ),
    )