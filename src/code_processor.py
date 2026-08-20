import base64

import requests

from config import GITHUB_TOKEN

from src.github_loader import (
    GitHubRepositoryError,
)


# =========================================================
# Constants
# =========================================================

MAX_FILE_SIZE = 1_000_000


# =========================================================
# GitHub headers
# =========================================================

def get_github_headers() -> dict:
    """
    Build headers for GitHub API requests.
    """

    headers = {
        "Accept": (
            "application/vnd.github+json"
        ),
        "X-GitHub-Api-Version": (
            "2022-11-28"
        ),
        "User-Agent": "RepoMind",
    }

    if GITHUB_TOKEN:

        headers["Authorization"] = (
            f"Bearer {GITHUB_TOKEN}"
        )

    return headers


# =========================================================
# GitHub file request
# =========================================================

def get_file_from_github(
    file_url: str,
) -> dict:
    """
    Get file information and content from GitHub.
    """

    response = requests.get(
        file_url,
        timeout=20,
        headers=get_github_headers(),
    )

    if response.status_code == 404:

        raise GitHubRepositoryError(
            "File was not found on GitHub."
        )

    if response.status_code in {
        401,
        403,
        429,
    }:

        if response.status_code == 401:

            raise GitHubRepositoryError(
                "GitHub authentication failed. "
                "Please check GITHUB_TOKEN."
            )

        remaining = response.headers.get(
            "X-RateLimit-Remaining"
        )

        if remaining == "0":

            raise GitHubRepositoryError(
                "GitHub API rate limit reached."
            )

        raise GitHubRepositoryError(
            "GitHub rejected the file request."
        )

    if not response.ok:

        raise GitHubRepositoryError(
            f"GitHub file request failed: "
            f"{response.status_code}"
        )

    try:

        return response.json()

    except ValueError as error:

        raise GitHubRepositoryError(
            "GitHub returned invalid JSON."
        ) from error


# =========================================================
# Decode Base64 content
# =========================================================

def decode_file_content(
    encoded_content: str,
) -> str:
    """
    Decode Base64 GitHub file content into UTF-8 text.
    """

    try:

        encoded_content = (
            encoded_content
            .replace("\n", "")
            .replace("\r", "")
        )

        decoded_bytes = base64.b64decode(
            encoded_content
        )

        return decoded_bytes.decode(
            "utf-8"
        )

    except (
        ValueError,
        UnicodeDecodeError,
    ) as error:

        raise GitHubRepositoryError(
            "File is not valid UTF-8 text."
        ) from error


# =========================================================
# Read one repository file
# =========================================================

def read_repository_file(
    file_info: dict,
) -> str:
    """
    Download and read one GitHub repository file.
    """

    file_path = file_info.get(
        "path",
        "unknown",
    )

    file_size = file_info.get(
        "size",
        0,
    )

    # -----------------------------------------------------
    # Skip very large files
    # -----------------------------------------------------

    if file_size > MAX_FILE_SIZE:

        raise GitHubRepositoryError(
            f"File is too large to process: "
            f"{file_path}"
        )

    file_url = file_info.get(
        "url"
    )

    if not file_url:

        raise GitHubRepositoryError(
            f"GitHub API URL is missing for: "
            f"{file_path}"
        )

    # -----------------------------------------------------
    # Download file
    # -----------------------------------------------------

    file_data = get_file_from_github(
        file_url
    )

    # -----------------------------------------------------
    # The most important check:
    #
    # If GitHub gives us "content", we can decode it.
    #
    # We don't rely exclusively on "type".
    # -----------------------------------------------------

    encoded_content = file_data.get(
        "content"
    )

    if encoded_content:

        return decode_file_content(
            encoded_content
        )

    # -----------------------------------------------------
    # Some GitHub responses may not provide content.
    # -----------------------------------------------------

    resource_type = file_data.get(
        "type",
        "unknown",
    )

    raise GitHubRepositoryError(
        f"GitHub did not return file content "
        f"for '{file_path}'. "
        f"API resource type: {resource_type}"
    )


# =========================================================
# Clean source code
# =========================================================

def clean_code(
    content: str,
) -> str:
    """
    Perform basic source-code cleaning.

    Comments are preserved intentionally.
    """

    if not content:

        return ""

    # Normalize line endings.
    content = content.replace(
        "\r\n",
        "\n",
    )

    content = content.replace(
        "\r",
        "\n",
    )

    lines = content.split("\n")

    cleaned_lines = []

    previous_line_empty = False

    for line in lines:

        is_empty = (
            line.strip() == ""
        )

        # Remove repeated blank lines.
        if (
            is_empty
            and previous_line_empty
        ):

            continue

        cleaned_lines.append(
            line.rstrip()
        )

        previous_line_empty = (
            is_empty
        )

    return "\n".join(
        cleaned_lines
    ).strip()


# =========================================================
# Process one file
# =========================================================

def process_file(
    file_info: dict,
) -> dict:
    """
    Download, decode, and clean one repository file.
    """

    raw_content = read_repository_file(
        file_info
    )

    cleaned_content = clean_code(
        raw_content
    )

    return {
        "path": file_info.get(
            "path",
            "",
        ),
        "content": cleaned_content,
        "size": file_info.get(
            "size",
            0,
        ),
        "sha": file_info.get(
            "sha"
        ),
    }


# =========================================================
# Process multiple files
# =========================================================

def process_files(
    files: list[dict],
) -> list[dict]:
    """
    Process all supported repository files.

    Files that cannot be processed are skipped.

    During development, failures are printed so that
    we can diagnose GitHub/API problems.
    """

    processed_files = []

    failed_files = 0

    for file_info in files:

        file_path = file_info.get(
            "path",
            "unknown",
        )

        try:

            processed_file = process_file(
                file_info
            )

            if not processed_file[
                "content"
            ]:

                print(
                    f"[RepoMind] Empty file: "
                    f"{file_path}"
                )

                continue

            processed_files.append(
                processed_file
            )

        except GitHubRepositoryError as error:

            failed_files += 1

            print(
                f"[RepoMind] Skipping file "
                f"{file_path}: {error}"
            )

    print(
        f"[RepoMind] Processed files: "
        f"{len(processed_files)}"
    )

    print(
        f"[RepoMind] Failed files: "
        f"{failed_files}"
    )

    return processed_files