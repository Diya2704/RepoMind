import streamlit as st

from src.github_loader import (
    GitHubRepositoryError,
    get_repository_info,
    get_supported_files,
    get_user_repositories,
)

from src.ingestion import ingest_repository

from src.rag_chain import generate_answer

from src.repository_analyzer import (
    analyze_repository,
    get_project_names,
)


# =========================================================
# Page configuration
# =========================================================

st.set_page_config(
    page_title="RepoMind",
    page_icon="🧠",
    layout="wide",
)


# =========================================================
# Session state
# =========================================================

DEFAULT_STATE = {
    "github_username": "",
    "repositories": [],
    "selected_repository": None,
    "repository_info": None,
    "repository_files": [],
    "repository_analysis": None,
    "ingestion_result": None,
    "projects": [],
    "selected_project": "Entire Repository",
    "analysis_complete": False,
    "messages": [],
}


for key, value in DEFAULT_STATE.items():

    if key not in st.session_state:

        st.session_state[key] = value


# =========================================================
# Helper functions
# =========================================================

def reset_repository_state():
    """
    Reset all state associated with the selected repository.
    """

    st.session_state.repository_info = None

    st.session_state.repository_files = []

    st.session_state.repository_analysis = None

    st.session_state.ingestion_result = None

    st.session_state.projects = []

    st.session_state.selected_project = (
        "Entire Repository"
    )

    st.session_state.analysis_complete = False

    st.session_state.messages = []


def load_repositories(username: str):
    """
    Load repositories belonging to a GitHub username.
    """

    with st.spinner(
        "Loading GitHub repositories..."
    ):

        repositories = get_user_repositories(
            username
        )

    st.session_state.repositories = (
        repositories
    )

    st.session_state.github_username = (
        username
    )

    st.session_state.selected_repository = None

    reset_repository_state()


def analyze_selected_repository(
    repository: dict,
):
    """
    Download, analyze, embed, and index the
    selected repository.
    """

    repository_url = repository.get(
        "html_url",
        "",
    )

    repository_name = repository.get(
        "full_name",
        "",
    )

    if not repository_url:

        raise GitHubRepositoryError(
            "Selected repository does not have "
            "a valid GitHub URL."
        )

    if not repository_name:

        raise GitHubRepositoryError(
            "Selected repository does not have "
            "a valid repository name."
        )

    # -----------------------------------------------------
    # Reset previous analysis
    # -----------------------------------------------------

    reset_repository_state()

    # -----------------------------------------------------
    # Repository information
    # -----------------------------------------------------

    with st.status(
        "Analyzing repository...",
        expanded=True,
    ) as status:

        st.write(
            "Getting repository information..."
        )

        repository_info = (
            get_repository_info(
                repository_url
            )
        )

        st.session_state.repository_info = (
            repository_info
        )

        st.write(
            "Finding supported source files..."
        )

        files = get_supported_files(
            repository_url
        )

        st.session_state.repository_files = (
            files
        )

        st.write(
            f"Found {len(files)} supported files."
        )

        # -------------------------------------------------
        # Repository analysis
        # -------------------------------------------------

        st.write(
            "Analyzing repository structure..."
        )

        analysis = analyze_repository(
            files
        )

        st.session_state.repository_analysis = (
            analysis
        )

        # -------------------------------------------------
        # Project detection
        # -------------------------------------------------

        projects = get_project_names(
            analysis
        )

        st.session_state.projects = (
            projects
        )

        # -------------------------------------------------
        # Ingestion
        # -------------------------------------------------

        st.write(
            "Processing source code..."
        )

        ingestion_result = ingest_repository(
            files,
            repository=repository_name,
        )

        st.session_state.ingestion_result = (
            ingestion_result
        )

        st.session_state.analysis_complete = (
            True
        )

        status.update(
            label="Repository analyzed successfully",
            state="complete",
        )


# =========================================================
# Header
# =========================================================

st.title(
    "🧠 RepoMind"
)

st.caption(
    "Understand GitHub repositories using "
    "AI-powered semantic code search."
)


# =========================================================
# Sidebar
# =========================================================

with st.sidebar:

    st.header(
        "GitHub Repository"
    )

    username = st.text_input(
        "GitHub Username",
        value=st.session_state.github_username,
        placeholder="e.g. octocat",
    )

    load_button = st.button(
        "Load Repositories",
        use_container_width=True,
    )

    if load_button:

        if not username.strip():

            st.error(
                "Please enter a GitHub username."
            )

        else:

            try:

                load_repositories(
                    username.strip()
                )

                st.success(
                    f"Loaded "
                    f"{len(st.session_state.repositories)} "
                    f"repositories."
                )

            except GitHubRepositoryError as error:

                st.error(
                    str(error)
                )

            except Exception as error:

                st.error(
                    f"Unexpected error: {error}"
                )


# =========================================================
# Repository selection
# =========================================================

repositories = (
    st.session_state.repositories
)


if not repositories:

    st.info(
        "Enter a GitHub username and click "
        "**Load Repositories** to begin."
    )

    st.stop()


st.subheader(
    "1. Select a Repository"
)


repository_options = [
    repository.get(
        "full_name",
        "Unknown repository",
    )
    for repository in repositories
]


selected_name = st.selectbox(
    "Repository",
    repository_options,
)


selected_repository = next(
    (
        repository
        for repository in repositories
        if repository.get(
            "full_name"
        ) == selected_name
    ),
    None,
)


st.session_state.selected_repository = (
    selected_repository
)


# =========================================================
# Repository information
# =========================================================

if selected_repository:

    description = selected_repository.get(
        "description"
    )

    language = selected_repository.get(
        "language"
    )

    stars = selected_repository.get(
        "stargazers_count",
        0,
    )

    forks = selected_repository.get(
        "forks_count",
        0,
    )

    col1, col2, col3, col4 = st.columns(
        4
    )

    with col1:

        st.metric(
            "Language",
            language or "Unknown",
        )

    with col2:

        st.metric(
            "Stars",
            stars,
        )

    with col3:

        st.metric(
            "Forks",
            forks,
        )

    with col4:

        st.metric(
            "Repository",
            selected_name,
        )

    if description:

        st.caption(
            description
        )


# =========================================================
# Analyze button
# =========================================================

st.subheader(
    "2. Analyze Repository"
)


if st.button(
    "🔍 Analyze Selected Repository",
    type="primary",
    use_container_width=True,
):

    if not selected_repository:

        st.error(
            "Please select a repository."
        )

    else:

        try:

            analyze_selected_repository(
                selected_repository
            )

            st.rerun()

        except GitHubRepositoryError as error:

            st.error(
                str(error)
            )

        except Exception as error:

            st.error(
                f"Analysis failed: {error}"
            )


# =========================================================
# Analysis results
# =========================================================

if st.session_state.analysis_complete:

    st.divider()

    st.subheader(
        "3. Repository Analysis"
    )

    ingestion = (
        st.session_state.ingestion_result
        or {}
    )

    analysis = (
        st.session_state.repository_analysis
        or {}
    )

    col1, col2, col3, col4 = st.columns(
        4
    )

    with col1:

        st.metric(
            "Files",
            ingestion.get(
                "processed_files",
                0,
            ),
        )

    with col2:

        st.metric(
            "Chunks",
            ingestion.get(
                "chunks",
                0,
            ),
        )

    with col3:

        st.metric(
            "Indexed",
            ingestion.get(
                "stored_documents",
                0,
            ),
        )

    with col4:

        st.metric(
            "Projects",
            len(
                st.session_state.projects
            ),
        )

    # -----------------------------------------------------
    # Project selection
    # -----------------------------------------------------

    st.subheader(
        "Choose Analysis Scope"
    )

    project_options = [
        "Entire Repository"
    ]

    project_options.extend(
        st.session_state.projects
    )

    selected_project = st.selectbox(
        "Project",
        project_options,
        index=project_options.index(
            st.session_state.selected_project
        )
        if (
            st.session_state.selected_project
            in project_options
        )
        else 0,
    )

    st.session_state.selected_project = (
        selected_project
    )

    # -----------------------------------------------------
    # Repository tree / analysis
    # -----------------------------------------------------

    with st.expander(
        "Repository Details"
    ):

        st.json(
            analysis
        )


# =========================================================
# Chat
# =========================================================

if st.session_state.analysis_complete:

    st.divider()

    st.subheader(
        "4. Ask RepoMind"
    )

    # -----------------------------------------------------
    # Display previous messages
    # -----------------------------------------------------

    for message in (
        st.session_state.messages
    ):

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )

            if (
                message["role"]
                == "assistant"
                and message.get("sources")
            ):

                st.markdown(
                    "**Sources**"
                )

                for source in message[
                    "sources"
                ]:

                    st.caption(
                        f"📄 {source}"
                    )

    # -----------------------------------------------------
    # Chat input
    # -----------------------------------------------------

    question = st.chat_input(
        "Ask a question about this repository..."
    )

    if question:

        # -------------------------------------------------
        # Add user message
        # -------------------------------------------------

        st.session_state.messages.append(
            {
                "role": "user",
                "content": question,
            }
        )

        with st.chat_message(
            "user"
        ):

            st.markdown(
                question
            )

        # -------------------------------------------------
        # Determine project scope
        # -------------------------------------------------

        if (
            st.session_state.selected_project
            == "Entire Repository"
        ):

            project = None

        else:

            project = (
                st.session_state.selected_project
            )

        repository_name = (
            st.session_state.repository_info.get(
                "full_name",
                "",
            )
        )

        # -------------------------------------------------
        # Generate answer
        # -------------------------------------------------

        with st.chat_message(
            "assistant"
        ):

            with st.spinner(
                "Searching repository and generating answer..."
            ):

                try:

                    result = generate_answer(
                        question=question,
                        repository=repository_name,
                        project=project,
                        n_results=5,
                        conversation=st.session_state.messages,
                    )

                    answer = result.get(
                        "answer",
                        "No answer was generated.",
                    )

                    sources = result.get(
                        "sources",
                        [],
                    )

                    st.markdown(
                        answer
                    )

                    # -------------------------------------
                    # Sources
                    # -------------------------------------

                    if sources:

                        st.markdown(
                            "**Sources**"
                        )

                        for source in sources:

                            st.caption(
                                f"📄 {source}"
                            )

                    # -------------------------------------
                    # Save assistant response
                    # -------------------------------------

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": sources,
                        }
                    )

                except Exception as error:

                    error_message = (
                        "I couldn't generate an "
                        f"answer: {error}"
                    )

                    st.error(
                        error_message
                    )

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                            "sources": [],
                        }
                    )