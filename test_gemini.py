from src.rag_chain import generate_answer


REPOSITORY = "pallets/flask"


QUESTION = (
    "Where is the Flask application object "
    "created, and what is the purpose of the "
    "Flask class?"
)


print("Sending question to RepoMind...")

result = generate_answer(
    question=QUESTION,
    repository=REPOSITORY,
    n_results=5,
)


print("\n==============================")
print("ANSWER")
print("==============================\n")

print(
    result["answer"]
)


print("\n==============================")
print("SOURCES")
print("==============================\n")

for source in result["sources"]:

    print(
        f"- {source}"
    )