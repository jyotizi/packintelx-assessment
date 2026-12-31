import re

USERS = {"alice": "A", "bob": "B"}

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

STOPWORDS = {"what", "is", "the", "our", "for", "how", "much", "many", "of",
             "a", "an", "are", "s"}


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOPWORDS


def retrieve(question, company):
    """Return every current passage of this company that covers the question."""
    # Filter by company and status BEFORE any text is scored.
    allowed = [d for d in DOCS if d[0] == company and d[2] == "current"]
    terms = words(question)
    if not terms:
        return []
    # Every content word must appear. No top-k cut, so conflicts are not hidden.
    return [d for d in allowed if terms <= words(d[3])]


def normalise(text):
    return " ".join(text.lower().split()).rstrip(".")


def generate(question, passages):
    """Answer only if all supporting passages say the same thing."""
    if len({normalise(d[3]) for d in passages}) != 1:
        return {"answer": FALLBACK, "sources": []}
    best = min(passages, key=lambda d: d[1])  # stable choice of one source
    return {"answer": best[3], "sources": [best[1]]}


def chat(user, body):
    if user not in USERS:
        raise PermissionError("Unknown user")
    company = USERS[user]  # body["company"] is deliberately ignored
    question = body["question"]
    return generate(question, retrieve(question, company))


if __name__ == "__main__":
    q = "What is our invoice retention?"
    for user, body in [
        ("alice", {"question": q}),
        ("bob", {"question": q}),
        ("alice", {"question": "What is our invoice approval limit?"}),
        ("alice", {"question": "What is our travel allowance?", "company": "B"}),
    ]:
        print(user, chat(user, body))