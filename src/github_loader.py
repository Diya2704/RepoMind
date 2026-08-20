from urllib.parse import urlparse

import requests

from config import GITHUB_TOKEN


# ---------------------------------------------------------
# Constants
# ---------------------------------------------------------

GITHUB_API_URL = "https://api.github.com"

SUPPORTED_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".cpp",
    ".c",
    ".html",
    ".css",
    ".md",
    ".json",
}

IGNORED_DIRECTORIES = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
}


# ---------------------------------------------------------
# Custom exception
# ---------------------------------------------------------

class GitHubRepositoryError(Exception):
    """Raised when a GitHub repository cannot be accessed."""


# ---------------------------------------------------------
# Parse a repository URL
# ---------------------------------------------------------

def parse_github_url(repo_url: str) -> tuple[str, str]:
    """
    Extract the repository owner and repository name
    from a GitHub repository URL.

    Example:

        https://github.com/username/project

    Returns:

        ("username", "project")
    """

    parsed_url = urlparse(repo_url.strip())

    # Check that the URL belongs to GitHub.
    if parsed_url.netloc.lower() not in {
        "github.com",
        "www.github.com",
    }:
        raise GitHubRepositoryError(
            "Please enter a valid GitHub repository URL."
        )

    # Remove leading/trailing "/" and split the path.
    path_parts = [
        part
        for part in parsed_url.path.strip("/").split("/")
        if part
    ]

    # A repository URL needs:
    #
    # /username/repository
    #
    if len(path_parts) < 2:
        raise GitHubRepositoryError(
            "GitHub URL should look like: "
            "https://github.com/username/repository"
        )

    owner = path_parts[0]

    repository = path_parts[1]

    # Support URLs ending with .git
    if repository.endswith(".git"):
        repository = repository[:-4]

    return owner, repository


# ---------------------------------------------------------
# Parse any GitHub input
# ---------------------------------------------------------

def parse_github_input(
    repo_input: str,
) -> tuple[str, str | None]:
    """
    Parse one of the following inputs:

    1. GitHub username

        Diya2704

    2. GitHub profile URL

        https://github.com/Diya2704

    3. GitHub repository URL

        https://github.com/Diya2704/RepoMind

    Returns:

        (username, repository_name)

    If only a username/profile is supplied:

        ("Diya2704", None)

    If a repository is supplied:

        ("Diya2704", "RepoMind")
    """

    value = repo_input.strip()

    if not value:
        raise GitHubRepositoryError(
            "Please enter a GitHub username or repository URL."
        )

    # -----------------------------------------------------
    # Plain username
    # -----------------------------------------------------

    if "://" not in value and "/" not in value:

        return value, None

    # -----------------------------------------------------
    # GitHub URL
    # -----------------------------------------------------

    parsed_url = urlparse(value)

    if parsed_url.netloc.lower() not in {
        "github.com",
        "www.github.com",
    }:
        raise GitHubRepositoryError(
            "Please enter a valid GitHub URL."
        )

    path_parts = [
        part
        for part in parsed_url.path.strip("/").split("/")
        if part
    ]

    if not path_parts:
        raise GitHubRepositoryError(
            "Please enter a GitHub username or repository URL."
        )

    username = path_parts[0]

    # -----------------------------------------------------
    # GitHub profile
    #
    # https://github.com/username
    # -----------------------------------------------------

    if len(path_parts) == 1:
        return username, None

    # -----------------------------------------------------
    # GitHub repository
    #
    # https://github.com/username/repository
    # -----------------------------------------------------

    repository = path_parts[1]

    if repository.endswith(".git"):
        repository = repository[:-4]

    return username, repository


# ---------------------------------------------------------
# GitHub API request
# ---------------------------------------------------------

def github_get(endpoint: str):
    """
    Send a GET request to the GitHub REST API.

    If GITHUB_TOKEN is configured, the request is
    authenticated and receives the higher authenticated
    API rate limit.

    If no token is configured, RepoMind falls back to
    unauthenticated public API access.
    """

    url = f"{GITHUB_API_URL}{endpoint}"

    headers = {
        "Accept": (
            "application/vnd.github+json"
        ),
        "X-GitHub-Api-Version": (
            "2022-11-28"
        ),
        "User-Agent": "RepoMind",
    }

    # -----------------------------------------------------
    # Optional authentication
    # -----------------------------------------------------

    if GITHUB_TOKEN:

        headers["Authorization"] = (
            f"Bearer {GITHUB_TOKEN}"
        )

    response = requests.get(
        url,
        timeout=20,
        headers=headers,
    )

    # -----------------------------------------------------
    # Not found
    # -----------------------------------------------------

    if response.status_code == 404:

        raise GitHubRepositoryError(
            "GitHub resource not found. "
            "Please check the username or repository URL."
        )

    # -----------------------------------------------------
    # Rate limit
    # -----------------------------------------------------

    if response.status_code in {
        403,
        429,
    }:

        remaining = response.headers.get(
            "X-RateLimit-Remaining"
        )

        reset = response.headers.get(
            "X-RateLimit-Reset"
        )

        if remaining == "0":

            message = (
                "GitHub API rate limit reached."
            )

            if reset:

                message += (
                    f" Rate limit reset timestamp: "
                    f"{reset}."
                )

            raise GitHubRepositoryError(
                message
            )

        raise GitHubRepositoryError(
            "GitHub rejected the API request. "
            "Please check your GitHub token and "
            "token permissions."
        )

    # -----------------------------------------------------
    # Other errors
    # -----------------------------------------------------

    if not response.ok:

        raise GitHubRepositoryError(
            f"GitHub API request failed "
            f"with status code "
            f"{response.status_code}."
        )

    return response.json()

# ---------------------------------------------------------
# Get repositories belonging to a GitHub user
# ---------------------------------------------------------

def get_user_repositories(
    username: str,
) -> list[dict]:
    """
    Get public repositories belonging to a GitHub user.

    Example:

        username = "Diya2704"

    Returns a list of repository dictionaries.
    """

    data = github_get(
        f"/users/{username}/repos"
        "?per_page=100"
        "&sort=updated"
    )

    repositories = []

    for repository in data:

        repositories.append(
            {
                "name": repository["name"],
                "full_name": repository["full_name"],
                "description": repository.get(
                    "description"
                ),
                "language": repository.get(
                    "language"
                ),
                "default_branch": repository.get(
                    "default_branch"
                ),
                "html_url": repository["html_url"],
                "stars": repository.get(
                    "stargazers_count",
                    0,
                ),
                "fork": repository.get(
                    "fork",
                    False,
                ),
            }
        )

    return repositories


# ---------------------------------------------------------
# Get repository information
# ---------------------------------------------------------

def get_repository_info(
    repo_url: str,
) -> dict:
    """
    Get basic information about a GitHub repository.
    """

    owner, repository = parse_github_url(
        repo_url
    )

    data = github_get(
        f"/repos/{owner}/{repository}"
    )

    return {
        "owner": data["owner"]["login"],
        "name": data["name"],
        "full_name": data["full_name"],
        "default_branch": data[
            "default_branch"
        ],
        "description": data.get(
            "description"
        ),
        "language": data.get(
            "language"
        ),
        "html_url": data.get(
            "html_url"
        ),
        "stars": data.get(
            "stargazers_count",
            0,
        ),
        "fork": data.get(
            "fork",
            False,
        ),
    }


# ---------------------------------------------------------
# Get repository file tree
# ---------------------------------------------------------

def get_repository_tree(
    repo_url: str,
) -> list[dict]:
    """
    Get the complete file tree of a GitHub repository.

    The recursive tree allows us to discover files inside
    nested folders.
    """

    repository_info = get_repository_info(
        repo_url
    )

    owner = repository_info["owner"]

    repository = repository_info["name"]

    branch = repository_info[
        "default_branch"
    ]

    endpoint = (
        f"/repos/{owner}/{repository}"
        f"/git/trees/{branch}"
        "?recursive=1"
    )

    data = github_get(endpoint)

    # GitHub can truncate very large trees.
    if data.get("truncated"):

        raise GitHubRepositoryError(
            "GitHub returned a truncated repository "
            "tree. This repository may be too large "
            "for the current RepoMind version."
        )

    return data.get(
        "tree",
        [],
    )


# ---------------------------------------------------------
# Check whether a file is supported
# ---------------------------------------------------------

def is_supported_file(
    file_path: str,
) -> bool:
    """
    Determine whether RepoMind should process a file.

    We currently support:

        .py
        .js
        .jsx
        .ts
        .tsx
        .java
        .cpp
        .c
        .html
        .css
        .md
        .json
    """

    normalized_path = (
        file_path.replace("\\", "/")
    )

    path_parts = normalized_path.split("/")

    # -----------------------------------------------------
    # Ignore unwanted directories
    # -----------------------------------------------------

    for directory in IGNORED_DIRECTORIES:

        if directory in path_parts:
            return False

    # -----------------------------------------------------
    # Files without an extension
    # -----------------------------------------------------

    filename = path_parts[-1]

    if "." not in filename:
        return False

    # -----------------------------------------------------
    # Get extension
    # -----------------------------------------------------

    extension = (
        "."
        + filename.rsplit(
            ".",
            1,
        )[-1].lower()
    )

    # -----------------------------------------------------
    # Check supported extension
    # -----------------------------------------------------

    return extension in SUPPORTED_EXTENSIONS


# ---------------------------------------------------------
# Get supported files
# ---------------------------------------------------------

def get_supported_files(
    repo_url: str,
) -> list[dict]:
    """
    Get all supported files from a GitHub repository.

    Each returned dictionary contains information such as:

        {
            "path": "src/app.py",
            "sha": "...",
            "url": "...",
            "size": 1234
        }
    """

    repository_tree = get_repository_tree(
        repo_url
    )

    supported_files = []

    for item in repository_tree:

        # GitHub uses:
        #
        # blob = file
        # tree = directory
        #

        if item.get("type") != "blob":
            continue

        file_path = item.get(
            "path",
            "",
        )

        if not is_supported_file(
            file_path
        ):
            continue

        supported_files.append(
            {
                "path": file_path,
                "sha": item.get(
                    "sha"
                ),
                "url": item.get(
                    "url"
                ),
                "size": item.get(
                    "size",
                    0,
                ),
            }
        )

    return supported_files