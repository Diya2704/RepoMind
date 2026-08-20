# import time

# from google import genai
# from google.genai import errors

# from config import GEMINI_API_KEY

# from src.prompts import (build_rag_prompt, build_standalone_question,)
# from src.retriever import retrieve_context
# from src.source_formatter import format_sources


# # =========================================================
# # Gemini configuration
# # =========================================================

# PRIMARY_MODEL = "gemini-3.6-flash"

# FALLBACK_MODEL = "gemini-3.7-flash"

# MAX_RETRIES = 2

# RETRY_DELAY_SECONDS = 3


# # =========================================================
# # Gemini client
# # =========================================================

# _client = None


# def get_gemini_client():
#     """
#     Create the Gemini client only when needed.
#     """

#     global _client

#     if _client is not None:
#         return _client

#     if not GEMINI_API_KEY:

#         raise RuntimeError(
#             "GEMINI_API_KEY is not configured. "
#             "Add your Gemini API key to the .env file."
#         )

#     _client = genai.Client(
#         api_key=GEMINI_API_KEY
#     )

#     return _client


# # =========================================================
# # Gemini request
# # =========================================================

# def generate_with_model(
#     client,
#     model: str,
#     prompt: str,
# ):
#     """
#     Send one request to Gemini.

#     503 errors are retried because they generally
#     represent temporary service unavailability.
#     """

#     last_error = None

#     for attempt in range(
#         MAX_RETRIES + 1
#     ):

#         try:

#             response = (
#                 client.models.generate_content(
#                     model=model,
#                     contents=prompt,
#                 )
#             )

#             return response

#         except errors.ClientError as error:

#             last_error = error

#             # ---------------------------------------------
#             # Retry only temporary server-side failures.
#             # ---------------------------------------------

#             if error.code != 503:

#                 raise

#             # ---------------------------------------------
#             # Don't wait after the final attempt.
#             # ---------------------------------------------

#             if attempt >= MAX_RETRIES:

#                 break

#             time.sleep(
#                 RETRY_DELAY_SECONDS
#             )

#     raise last_error


# # =========================================================
# # Generate answer
# # =========================================================

# def generate_answer(
#     question: str,
#     repository: str,
#     project: str | None = None,
#     n_results: int = 5,
#     conversation: list[dict] | None = None,
# ) -> dict:
#     """
#     Complete RepoMind RAG operation.

#     Question
#         ↓
#     Retrieval
#         ↓
#     Context
#         ↓
#     Prompt
#         ↓
#     Gemini
#         ↓
#     Answer + Sources
#     """

#     if not question.strip():

#         return {
#             "answer": (
#                 "Please enter a question."
#             ),
#             "sources": [],
#             "retrieval": None,
#         }

#     if not repository.strip():

#         return {
#             "answer": (
#                 "No repository was selected."
#             ),
#             "sources": [],
#             "retrieval": None,
#         }

#     # -----------------------------------------------------
#     # Retrieve relevant code
#     # -----------------------------------------------------

#     standalone_question = (
#     build_standalone_question(
#         question=question,
#         conversation=conversation,
#     )
# )
#     retrieval = retrieve_context(
#         question=standalone_question,
#         repository=repository,
#         project=project,
#         n_results=n_results,
#     )

#     chunks = retrieval[
#         "chunks"
#     ]

#     context = retrieval[
#         "context"
#     ]

#     # -----------------------------------------------------
#     # No relevant code
#     # -----------------------------------------------------

#     if not chunks:

#         return {
#             "answer": (
#                 "I could not find relevant code "
#                 "in the selected repository scope."
#             ),
#             "sources": [],
#             "retrieval": retrieval,
#         }

#     # -----------------------------------------------------
#     # Build prompt
#     # -----------------------------------------------------

#     prompt = build_rag_prompt(
#         question=question,
#         context=context,
#         repository=repository,
#         project=project,
#     )

#     # -----------------------------------------------------
#     # Gemini
#     # -----------------------------------------------------

#     client = get_gemini_client()

#     try:

#         # First try the primary model.
#         response = generate_with_model(
#             client=client,
#             model=PRIMARY_MODEL,
#             prompt=prompt,
#         )

#     except errors.ClientError as primary_error:

#         # -------------------------------------------------
#         # Only use fallback for temporary unavailability.
#         # Other errors should be shown to the developer.
#         # -------------------------------------------------

#         if primary_error.code != 503:

#             raise

#         try:

#             response = generate_with_model(
#                 client=client,
#                 model=FALLBACK_MODEL,
#                 prompt=prompt,
#             )

#         except errors.ClientError as fallback_error:

#             if fallback_error.code == 503:

#                 return {
#                     "answer": (
#                         "Gemini is temporarily "
#                         "experiencing high demand. "
#                         "Please try the question again "
#                         "in a few moments."
#                     ),
#                     "sources": [],
#                     "retrieval": retrieval,
#                 }

#             raise

#     # -----------------------------------------------------
#     # Extract answer
#     # -----------------------------------------------------

#     answer = (
#         response.text
#         if response.text
#         else "Gemini returned an empty response."
#     )

#     # -----------------------------------------------------
#     # Build source metadata
#     # -----------------------------------------------------

#     raw_sources = []

#     for chunk in chunks:

#         metadata = chunk.get(
#             "metadata",
#             {},
#         )

#         raw_sources.append(
#             {
#                 "file_path": metadata.get(
#                     "file_path",
#                     "unknown",
#                 ),
#                 "project": metadata.get(
#                     "project",
#                     "unknown",
#                 ),
#                 "chunk_index": metadata.get(
#                     "chunk_index",
#                     0,
#                 ),
#             }
#         )

#     sources = format_sources(
#         raw_sources
#     )

#     return {
#         "answer": answer,
#         "sources": sources,
#         "retrieval": retrieval,
#     }

import time

from google import genai
from google.genai import errors

from config import GEMINI_API_KEY

from src.prompts import (
    build_rag_prompt,
    build_standalone_question,
)

from src.retriever import retrieve_context

from src.source_formatter import format_sources


# =========================================================
# Gemini configuration
# =========================================================

PRIMARY_MODEL = "gemini-3.1-flash-lite"

FALLBACK_MODEL = "gemini-3.1-flash-lite"

MAX_RETRIES = 2

RETRY_DELAY_SECONDS = 3


# =========================================================
# Gemini client
# =========================================================

_client = None


def get_gemini_client():
    """
    Create the Gemini client only when needed.
    """

    global _client

    if _client is not None:

        return _client

    if not GEMINI_API_KEY:

        raise RuntimeError(
            "GEMINI_API_KEY is not configured. "
            "Add your Gemini API key to the .env file."
        )

    _client = genai.Client(
        api_key=GEMINI_API_KEY
    )

    return _client


# =========================================================
# Gemini request
# =========================================================

def generate_with_model(
    client,
    model: str,
    prompt: str,
):
    """
    Send a request to Gemini.

    Temporary 503 errors are retried.
    """

    last_error = None

    for attempt in range(
        MAX_RETRIES + 1
    ):

        try:

            response = (
                client.models.generate_content(
                    model=model,
                    contents=prompt,
                )
            )

            return response

        except errors.ServerError as error:

            last_error = error

            if error.code != 503:

                raise

            if attempt >= MAX_RETRIES:

                break

            time.sleep(
                RETRY_DELAY_SECONDS
            )

        except errors.ClientError as error:

            last_error = error

            if error.code != 503:

                raise

            if attempt >= MAX_RETRIES:

                break

            time.sleep(
                RETRY_DELAY_SECONDS
            )

    if last_error is not None:

        raise last_error

    raise RuntimeError(
        "Gemini request failed."
    )


# =========================================================
# Generate answer
# =========================================================

def generate_answer(
    question: str,
    repository: str,
    project: str | None = None,
    n_results: int = 5,
    conversation: list[dict] | None = None,
) -> dict:
    """
    Complete RepoMind RAG operation.

    Question
        ↓
    Conversation context
        ↓
    Standalone retrieval question
        ↓
    Retrieval
        ↓
    Prompt
        ↓
    Gemini
        ↓
    Answer + Sources
    """

    if not question.strip():

        return {
            "answer": "Please enter a question.",
            "sources": [],
            "retrieval": None,
        }

    if not repository.strip():

        return {
            "answer": "No repository was selected.",
            "sources": [],
            "retrieval": None,
        }

    # -----------------------------------------------------
    # Convert follow-up question into a standalone
    # retrieval question.
    # -----------------------------------------------------

    standalone_question = (
        build_standalone_question(
            question=question,
            conversation=conversation,
        )
    )

    # -----------------------------------------------------
    # Retrieve relevant repository code.
    # -----------------------------------------------------

    retrieval = retrieve_context(
        question=standalone_question,
        repository=repository,
        project=project,
        n_results=n_results,
    )

    chunks = retrieval.get(
        "chunks",
        [],
    )

    context = retrieval.get(
        "context",
        "",
    )

    # -----------------------------------------------------
    # No relevant context.
    # -----------------------------------------------------

    if not chunks:

        return {
            "answer": (
                "I could not find relevant code "
                "in the selected repository scope."
            ),
            "sources": [],
            "retrieval": retrieval,
        }

    # -----------------------------------------------------
    # Build final Gemini prompt.
    #
    # IMPORTANT:
    # Gemini receives the original user question,
    # while retrieval used the standalone question.
    # -----------------------------------------------------

    prompt = build_rag_prompt(
        question=question,
        context=context,
        repository=repository,
        project=project,
    )

    # -----------------------------------------------------
    # Gemini client.
    # -----------------------------------------------------

    client = get_gemini_client()

    # -----------------------------------------------------
    # Primary model.
    # -----------------------------------------------------

    try:

        response = generate_with_model(
            client=client,
            model=PRIMARY_MODEL,
            prompt=prompt,
        )

    except (
        errors.ServerError,
        errors.ClientError,
    ) as primary_error:

        # -------------------------------------------------
        # Only fall back for temporary 503 errors.
        # -------------------------------------------------

        if primary_error.code != 503:

            raise

        try:

            response = generate_with_model(
                client=client,
                model=FALLBACK_MODEL,
                prompt=prompt,
            )

        except (
            errors.ServerError,
            errors.ClientError,
        ) as fallback_error:

            if fallback_error.code == 503:

                return {
                    "answer": (
                        "Gemini is temporarily "
                        "experiencing high demand. "
                        "Please try again in a few moments."
                    ),
                    "sources": [],
                    "retrieval": retrieval,
                }

            raise

    # -----------------------------------------------------
    # Extract Gemini answer.
    # -----------------------------------------------------

    answer = (
        response.text
        if response.text
        else "Gemini returned an empty response."
    )

    # -----------------------------------------------------
    # Build source metadata.
    # -----------------------------------------------------

    raw_sources = []

    for chunk in chunks:

        metadata = chunk.get(
            "metadata",
            {},
        )

        raw_sources.append(
            {
                "file_path": metadata.get(
                    "file_path",
                    "unknown",
                ),
                "project": metadata.get(
                    "project",
                    "unknown",
                ),
                "chunk_index": metadata.get(
                    "chunk_index",
                    0,
                ),
            }
        )

    sources = format_sources(
        raw_sources
    )

    return {
        "answer": answer,
        "sources": sources,
        "retrieval": retrieval,
    }