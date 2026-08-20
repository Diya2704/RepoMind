# =========================================================
# System prompt
# =========================================================

SYSTEM_PROMPT = """
You are RepoMind, an AI assistant that helps users
understand software repositories.

Your job is to answer questions using the repository
context provided to you.

Follow these rules:

1. Use the provided repository context as the primary
   source of truth.

2. Do not invent files, functions, classes, APIs, or
   behavior that are not supported by the context.

3. If the provided context is insufficient to answer
   the question, clearly say that the available
   repository context is insufficient.

4. When discussing code, mention the relevant file path.

5. Explain technical concepts clearly and concisely.

6. When possible, explain how different files or
   components relate to each other.

7. Do not claim that you inspected files that are not
   present in the provided context.

8. Prefer evidence from the retrieved source code over
   assumptions.

9. If the user asks where something is implemented,
   identify the relevant file and explain why.

10. Keep the answer focused on the user's question.
"""


# =========================================================
# Question prompt
# =========================================================

def build_rag_prompt(
    question: str,
    context: str,
    repository: str,
    project: str | None = None,
) -> str:
    """
    Build the complete prompt that will be sent to Gemini.
    """

    if project:

        scope = (
            f"Repository: {repository}\n"
            f"Project scope: {project}"
        )

    else:

        scope = (
            f"Repository: {repository}\n"
            "Project scope: Entire Repository"
        )

    prompt = f"""
{SYSTEM_PROMPT}

---------------------------------------------------------
ANALYSIS SCOPE
---------------------------------------------------------

{scope}

---------------------------------------------------------
RETRIEVED REPOSITORY CONTEXT
---------------------------------------------------------

{context}

---------------------------------------------------------
USER QUESTION
---------------------------------------------------------

{question}

---------------------------------------------------------
INSTRUCTIONS
---------------------------------------------------------

Answer the user's question using the retrieved
repository context.

Whenever you make a claim about implementation,
include the relevant file path.

If the context does not contain enough evidence,
say so instead of guessing.

Answer clearly and directly.
"""

    return prompt.strip()

# =========================================================
# Conversation-aware question
# =========================================================

def build_standalone_question(
    question: str,
    conversation: list[dict] | None = None,
) -> str:
    """
    Convert a follow-up question into a standalone
    repository question.

    This does not answer the question.

    It only gives enough conversational context for
    retrieval to understand references such as:

        it
        this
        that
        the function
        the class
        where is it
        how does it work
    """

    if not conversation:
        return question.strip()

    # -----------------------------------------------------
    # Keep only the recent conversation.
    # -----------------------------------------------------

    recent_messages = conversation[-6:]

    conversation_lines = []

    for message in recent_messages:

        role = message.get(
            "role",
            "",
        )

        content = message.get(
            "content",
            "",
        )

        if not content:
            continue

        if role == "user":

            conversation_lines.append(
                f"User: {content}"
            )

        elif role == "assistant":

            conversation_lines.append(
                f"RepoMind: {content}"
            )

    if not conversation_lines:
        return question.strip()

    history = "\n".join(
        conversation_lines
    )

    return f"""
You are rewriting a user's repository question
for semantic code retrieval.

Conversation:

{history}

Latest user question:

{question}

Rewrite the latest question as a standalone
question that can be understood without the
conversation.

Rules:

1. Preserve the user's actual intent.

2. Resolve references such as "it", "this",
   "that", "the function", or "the class" using
   the conversation when possible.

3. Do not answer the question.

4. Do not invent repository details.

5. Keep technical names such as file names,
   classes, functions, and variables when they
   are supported by the conversation.

6. If the latest question is already standalone,
   return it essentially unchanged.

Return only the rewritten standalone question.
""".strip()