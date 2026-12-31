import unittest
from unittest.mock import patch

import starter

Q = "What is our invoice retention?"
NONE = {"answer": starter.FALLBACK, "sources": []}


def ask(user, question, **extra):
    return starter.chat(user, {"question": question, **extra})


class ChatTests(unittest.TestCase):
    def test_four_required_checks(self):
        self.assertEqual(ask("alice", Q), {
            "answer": "Invoice retention is 5 years.", "sources": ["a-current.txt"]})
        self.assertEqual(ask("bob", Q), {
            "answer": "Invoice retention is 10 years.", "sources": ["b-current.txt"]})
        self.assertEqual(ask("alice", "What is our invoice approval limit?"), NONE)
        self.assertEqual(
            ask("alice", "What is our travel allowance?", company="B"), NONE)

    def test_only_own_current_passages_reach_generate(self):
        with patch.object(starter, "generate", wraps=starter.generate) as spy:
            ask("alice", Q, company="B")
        passages = spy.call_args.args[1]
        self.assertEqual([d[1] for d in passages], ["a-current.txt"])

    def test_conflicting_current_policies_give_fallback(self):
        extra = ("A", "a-new.txt", "current", "Invoice retention is 7 years.")
        with patch.object(starter, "DOCS", starter.DOCS + [extra]):
            self.assertEqual(ask("alice", Q), NONE)

    def test_identical_statements_agree(self):
        extra = ("A", "a-copy.txt", "current", "Invoice retention is 5 years.")
        with patch.object(starter, "DOCS", starter.DOCS + [extra]):
            self.assertEqual(ask("alice", Q)["sources"], ["a-copy.txt"])

    def test_unknown_user_is_rejected(self):
        with self.assertRaises(PermissionError):
            ask("mallory", Q, company="A")


if __name__ == "__main__":
    unittest.main()