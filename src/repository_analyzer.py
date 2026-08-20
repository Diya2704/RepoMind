from collections import Counter, defaultdict
from pathlib import PurePosixPath


# =========================================================
# Language detection
# =========================================================

LANGUAGE_BY_EXTENSION = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript / React",
    ".ts": "TypeScript",
    ".tsx": "TypeScript / React",
    ".java": "Java",
    ".cpp": "C++",
    ".c": "C",
    ".html": "HTML",
    ".css": "CSS",
    ".md": "Markdown",
    ".json": "JSON",
}


# =========================================================
# Important files
# =========================================================

IMPORTANT_FILES = {
    "README.md",
    "README",

    # Python
    "requirements.txt",
    "pyproject.toml",
    "setup.py",
    "setup.cfg",

    # JavaScript / Node
    "package.json",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",

    # Java
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",

    # Docker
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",

    # Environment example
    ".env.example",
}


# =========================================================
# Possible application entry points
# =========================================================

ENTRY_POINT_NAMES = {
    "main.py",
    "app.py",
    "server.py",
    "run.py",

    "main.js",
    "index.js",
    "server.js",
    "app.js",

    "main.ts",
    "index.ts",
    "server.ts",
    "app.ts",

    "main.java",
    "Main.java",

    "main.cpp",
    "main.c",
}


# =========================================================
# File extension
# =========================================================

def get_extension(file_path: str) -> str:
    """
    Return the lowercase extension of a file.

    Example:

        src/app.py

    returns:

        .py
    """

    path = PurePosixPath(file_path)

    return path.suffix.lower()


# =========================================================
# Language detection
# =========================================================

def detect_language(file_path: str) -> str:
    """
    Detect the programming language or file type
    from the file extension.
    """

    extension = get_extension(file_path)

    return LANGUAGE_BY_EXTENSION.get(
        extension,
        "Unknown",
    )


# =========================================================
# Project detection
# =========================================================

def detect_projects(
    file_paths: list[str],
) -> list[str]:
    """
    Detect candidate projects from the repository.

    Current MVP rule:

    If a file is:

        backend/app.py

    then:

        backend

    is considered a project candidate.

    Root-level files are grouped under:

        Repository Root
    """

    projects = set()

    for file_path in file_paths:

        path_parts = PurePosixPath(
            file_path
        ).parts

        if len(path_parts) == 1:

            projects.add(
                "Repository Root"
            )

        else:

            projects.add(
                path_parts[0]
            )

    return sorted(
        projects,
        key=str.lower,
    )


# =========================================================
# Get project names
# =========================================================

def get_project_names(
    analysis: dict,
) -> list[str]:
    """
    Return the detected project names from
    repository analysis.

    This is a convenience function used by the
    Streamlit application.
    """

    return analysis.get(
        "projects",
        [],
    )


# =========================================================
# Group files by project
# =========================================================

def group_files_by_project(
    file_paths: list[str],
) -> dict[str, list[str]]:
    """
    Group repository files according to their
    top-level project/folder.
    """

    grouped_files = defaultdict(list)

    for file_path in sorted(
        file_paths,
        key=str.lower,
    ):

        path_parts = PurePosixPath(
            file_path
        ).parts

        if len(path_parts) == 1:

            project = (
                "Repository Root"
            )

        else:

            project = path_parts[0]

        grouped_files[
            project
        ].append(file_path)

    return dict(grouped_files)


# =========================================================
# Find README
# =========================================================

def find_readme(
    file_paths: list[str],
) -> str | None:
    """
    Find the most likely README file.

    Root-level README files are preferred.
    """

    readme_files = []

    for file_path in file_paths:

        filename = PurePosixPath(
            file_path
        ).name.lower()

        if filename in {
            "readme",
            "readme.md",
        }:

            readme_files.append(
                file_path
            )

    if not readme_files:

        return None

    # Prefer root README.
    root_readmes = [
        path
        for path in readme_files
        if len(
            PurePosixPath(path).parts
        ) == 1
    ]

    if root_readmes:

        return sorted(
            root_readmes,
            key=str.lower,
        )[0]

    return sorted(
        readme_files,
        key=str.lower,
    )[0]


# =========================================================
# Find important files
# =========================================================

def find_important_files(
    file_paths: list[str],
) -> list[str]:
    """
    Find files that are useful for understanding
    a repository.
    """

    important_files = []

    important_names = {
        name.lower()
        for name in IMPORTANT_FILES
    }

    for file_path in file_paths:

        filename = PurePosixPath(
            file_path
        ).name.lower()

        if filename in important_names:

            important_files.append(
                file_path
            )

    return sorted(
        important_files,
        key=str.lower,
    )


# =========================================================
# Find entry points
# =========================================================

def find_entry_points(
    file_paths: list[str],
) -> list[str]:
    """
    Find files that are likely to start an
    application.
    """

    entry_points = []

    entry_names = {
        name.lower()
        for name in ENTRY_POINT_NAMES
    }

    for file_path in file_paths:

        filename = PurePosixPath(
            file_path
        ).name.lower()

        if filename in entry_names:

            entry_points.append(
                file_path
            )

    return sorted(
        entry_points,
        key=str.lower,
    )


# =========================================================
# Language statistics
# =========================================================

def build_language_statistics(
    file_paths: list[str],
) -> dict[str, int]:
    """
    Count files by detected language.
    """

    language_counter = Counter()

    for file_path in file_paths:

        language = detect_language(
            file_path
        )

        language_counter[
            language
        ] += 1

    return dict(
        language_counter
    )


# =========================================================
# Extension statistics
# =========================================================

def build_extension_statistics(
    file_paths: list[str],
) -> dict[str, int]:
    """
    Count files by extension.
    """

    extension_counter = Counter()

    for file_path in file_paths:

        extension = get_extension(
            file_path
        )

        if not extension:

            extension = "[no extension]"

        extension_counter[
            extension
        ] += 1

    return dict(
        extension_counter
    )


# =========================================================
# Complete repository analysis
# =========================================================

def analyze_repository(
    files: list[dict],
) -> dict:
    """
    Analyze a repository using the file information
    returned by github_loader.py.

    Example input:

        [
            {
                "path": "src/app.py",
                "sha": "...",
                "url": "...",
                "size": 1234
            }
        ]

    Returns a structured analysis dictionary.
    """

    file_paths = [
        file["path"]
        for file in files
    ]

    projects = detect_projects(
        file_paths
    )

    project_files = (
        group_files_by_project(
            file_paths
        )
    )

    language_statistics = (
        build_language_statistics(
            file_paths
        )
    )

    extension_statistics = (
        build_extension_statistics(
            file_paths
        )
    )

    readme = find_readme(
        file_paths
    )

    important_files = (
        find_important_files(
            file_paths
        )
    )

    entry_points = (
        find_entry_points(
            file_paths
        )
    )

    return {
        "file_count": len(
            file_paths
        ),

        "files": file_paths,

        "projects": projects,

        "project_files": project_files,

        "languages": language_statistics,

        "extensions": extension_statistics,

        "readme": readme,

        "important_files": important_files,

        "entry_points": entry_points,
    }


# =========================================================
# Build repository tree
# =========================================================

def build_tree_lines(
    file_paths: list[str],
) -> list[str]:
    """
    Convert repository paths into a readable
    tree structure.

    Example:

        src/app.py
        src/utils.py

    becomes:

        src/
        ├── app.py
        └── utils.py
    """

    root = {}

    # -----------------------------------------------------
    # Build nested dictionary
    # -----------------------------------------------------

    for file_path in sorted(
        file_paths,
        key=str.lower,
    ):

        parts = PurePosixPath(
            file_path
        ).parts

        current = root

        for part in parts:

            if part not in current:

                current[part] = {}

            current = current[part]

    lines = []

    # -----------------------------------------------------
    # Recursively build tree
    # -----------------------------------------------------

    def walk(
        node: dict,
        prefix: str = "",
    ):

        items = sorted(
            node.items(),
            key=lambda item: (
                not bool(item[1]),
                item[0].lower(),
            ),
        )

        for index, (
            name,
            children,
        ) in enumerate(items):

            is_last = (
                index == len(items) - 1
            )

            if is_last:

                connector = "└── "

            else:

                connector = "├── "

            lines.append(
                f"{prefix}"
                f"{connector}"
                f"{name}"
            )

            if children:

                if is_last:

                    child_prefix = (
                        prefix + "    "
                    )

                else:

                    child_prefix = (
                        prefix + "│   "
                    )

                walk(
                    children,
                    child_prefix,
                )

    walk(root)

    return lines