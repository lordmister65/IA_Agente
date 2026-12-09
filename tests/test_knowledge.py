import unittest
from agent.knowledge import KnowledgeBase, tokenize

class OfflineKnowledgeTests(unittest.TestCase):
    def test_tokenize_portuguese(self):
        self.assertEqual(tokenize("O que é física quântica?"), ["fisica","quantica"])
    def test_no_db_safe(self):
        self.assertEqual(KnowledgeBase("__nao_existe__.db").search("Psicologia"), [])
    def test_no_db_context(self):
        self.assertEqual(KnowledgeBase("__nao_existe__.db").context("historia"), ("", []))

if __name__ == "__main__":
    unittest.main()
