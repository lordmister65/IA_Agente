"""Histórico com limite para reduzir uso de RAM e contexto."""
from config import SYSTEM_PROMPT

class Conversation:
    def __init__(self, turns=4):
        self.turns = max(0, turns)
        self.history = []

    def messages(self, question):
        recent = self.history[-2 * self.turns:] if self.turns else []
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            *recent,
            {"role": "user", "content": question},
        ]

    def remember(self, question, answer):
        self.history.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ])
        self.history = self.history[-2 * self.turns:] if self.turns else []

    def clear(self):
        self.history.clear()
