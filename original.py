
import re

USERS = {
    "alice": "A",
    "bob": "B"
}

# company, filename, status, passage
DOCS = [
    ("B", "b-current.txt", "current", "Invoice retention is 10 years."),
    ("A", "a-old.txt", "archived", "Invoice retention is 3 years."),
    ("A", "a-current.txt", "current", "Invoice retention is 5 years."),
    ("B", "b-travel.txt", "current", "Travel allowance is EUR 90 per day."),
    ("A", "a-leave.txt", "current", "Annual leave is 28 days."),
    ("B", "b-leave.txt", "current", "Annual leave is 32 days."),
]

FALLBACK = "I couldn't find a supported answer."


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - {
        "what", "is", "the", "our", "for", "how", "much", "many", "of"
    }


def score(question, doc):
    return len(words(question).intersection(words(doc[3])))


def retrieve(question, company):
    return sorted(
        DOCS,
        key=lambda d: score(question, d),
        reverse=True
    )[:3]


def generate(question, passages):
    return passages[0][3] if passages else FALLBACK


def chat(user, body):
    company = body.get("company", USERS.get(user))
    question = body["question"]

    hits = retrieve(question, company)
    answer = generate(question, hits)

    return {
        "answer": answer,
        "sources": [d[1] for d in hits]
    }


if __name__ == "__main__":
    q = "What is our invoice retention?"

    for user, body in [
        ("alice", {"question": q}),
        ("bob", {"question": q}),
        ("alice", {"question": "What is our invoice approval limit?"}),
        ("alice", {
            "question": "What is our travel allowance?",
            "company": "B"
        }),
    ]:
        print(user, chat(user, body))
