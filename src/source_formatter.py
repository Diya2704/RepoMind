from typing import Any


def format_source(
    source: dict[str, Any],
) -> str:
    """
    Format one retrieved source for display.
    """

    file_path = source.get(
        "file_path",
        "unknown",
    )

    project = source.get(
        "project",
        "unknown",
    )

    chunk_index = source.get(
        "chunk_index",
        0,
    )

    return (
        f"{file_path} "
        f"(project: {project}, "
        f"chunk: {chunk_index})"
    )


def format_sources(
    sources: list[dict[str, Any]],
) -> list[str]:
    """
    Convert retrieved source metadata into
    human-readable source references.
    """

    formatted = []

    seen = set()

    for source in sources:

        formatted_source = format_source(
            source
        )

        if formatted_source in seen:
            continue

        seen.add(
            formatted_source
        )

        formatted.append(
            formatted_source
        )

    return formatted