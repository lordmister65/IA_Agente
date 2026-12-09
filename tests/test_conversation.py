import unittest

from agent.conversation import Conversation

class ConversationTests(unittest.TestCase):
    def test_system_prompt(self):
        messages = Conversation().messages("Oi")
        self.assertEqual([m["role"] for m in messages], ["system", "user"])

    def test_history_limit(self):
        c = Conversation(turns=1)
        c.remember("A", "B")
        c.remember("C", "D")
        self.assertEqual([m["content"] for m in c.messages("E")[1:]], ["C", "D", "E"])

    def test_clear(self):
        c = Conversation()
        c.remember("Oi", "Olá")
        c.clear()
        self.assertEqual(len(c.messages("Oi novamente")), 2)

    def test_zero_history(self):
        c = Conversation(turns=0)
        c.remember("Oi", "Olá")
        self.assertEqual(len(c.messages("Teste")), 2)

if __name__ == "__main__":
    unittest.main()
