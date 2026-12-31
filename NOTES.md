# Company Knowledge Assistant: notes

## Diagnosis (original code, Alice's first request)
Passages sent to the generator, in order: b-current (10 years), a-old (3 years, archived), a-current (5 years).
Response: "Invoice retention is 10 years." with sources b-current.txt, a-old.txt, a-current.txt.

Risks:
1. Cross-company leak: there is no company filter, and body["company"] is trusted. I would fix this first, because it exposes another customer's data.
2. Archived policies are retrieved and can be answered from.
3. No evidence check: the top 3 are returned even with a score of zero.
4. Unknown users are not rejected, and all retrieved files are cited.

## How a passage is judged to answer a question
After filtering to the caller's company and current documents, every content word of the question must appear in the passage. If the matching passages differ, or there are none, the fallback is returned.

Where it fails:
- False positive: "Invoice retention is not defined here." contains both words and would be returned.
- False negative: "How long do we keep invoices?" returns the fallback.
- Missed conflict: a second policy worded "Invoices are kept for 7 years." does not match, so "5 years" is still returned.

## What the tests catch
- Four checks: wrong company, archived answer, unsupported answer, spoofed company.
- Spy on generate: leaked or archived passages, even when the final answer looks correct.
- Conflict: silently picking one of two policies.
- Identical statements: treating duplicates as a conflict.
- Unknown user: access without membership.

## Adaptation
With a second current policy for A that gives a different answer in the same wording, the result is the fallback with no sources (see the conflict test). Differences in wording can hide a conflict.

With real embeddings and an LLM (proposed, not built):
- Keep the company and status filter inside the vector query, before similarity ranking.
- Build a labelled set: answerable, unanswerable, paraphrased, conflicting and cross-company questions.
- Retrieval: recall@k, precision@k, and zero cross-company or archived hits.
- Answers: unsupported-answer rate, wrong fallback rate and citation accuracy, with human review of a sample to check any LLM judge.
- Tune the similarity threshold on one set and report on a separate one.

## Remaining risks and next test
No stemming or synonyms; documents are in memory. Next test: the paraphrased conflict above.