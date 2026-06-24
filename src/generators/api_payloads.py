"""
api_payloads.py
===============
ApiPayloadGenerator — generates synthetic LLM API request payloads
for use in API contract tests and load simulation.

Generates:
  - Valid chat completion requests (varying model, messages, params)
  - Valid embedding requests
  - Malformed requests for negative testing
  - Multi-turn conversation payloads
"""

from __future__ import annotations

import random
from dataclasses import dataclass


MODELS = ["mock-gpt-4", "mock-gpt-3.5", "mock-claude"]

SYSTEM_PROMPTS = [
    "You are a helpful assistant.",
    "You are a concise technical writer.",
    "You are a friendly customer support agent.",
    "Answer only with factual information.",
    "You are an expert in Python programming.",
]

USER_MESSAGES = [
    "What is Python?",
    "Explain cloud computing in one sentence.",
    "What is a REST API?",
    "How does machine learning work?",
    "What is the capital of France?",
    "Summarise the concept of recursion.",
    "What is the difference between SQL and NoSQL?",
    "Explain what a docker container is.",
    "What is Kubernetes used for?",
    "How do I reverse a string in Python?",
]

EMBEDDING_INPUTS = [
    "The quick brown fox jumps over the lazy dog.",
    "Machine learning models require large datasets.",
    "Python is a versatile programming language.",
    "Cloud computing provides on-demand resources.",
    "API contract testing validates service interfaces.",
]


class ApiPayloadGenerator:

    def __init__(self, seed: int | None = None):
        self._rng = random.Random(seed)

    # ── Valid payloads ────────────────────────────────────────

    def chat_payload(self,
                     model: str | None = None,
                     include_system: bool | None = None,
                     temperature: float | None = None,
                     max_tokens: int | None = None) -> dict:
        """Generate one valid chat completions request."""
        use_system = include_system if include_system is not None \
                     else self._rng.random() > 0.5

        messages = []
        if use_system:
            messages.append({
                "role":    "system",
                "content": self._rng.choice(SYSTEM_PROMPTS),
            })
        messages.append({
            "role":    "user",
            "content": self._rng.choice(USER_MESSAGES),
        })

        payload: dict = {
            "model":    model or self._rng.choice(MODELS),
            "messages": messages,
        }

        if temperature is not None:
            payload["temperature"] = temperature
        elif self._rng.random() > 0.6:
            payload["temperature"] = round(self._rng.uniform(0.0, 1.5), 2)

        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        elif self._rng.random() > 0.7:
            payload["max_tokens"] = self._rng.choice([256, 512, 1024, 2048])

        return payload

    def multi_turn_payload(self, turns: int = 3) -> dict:
        """Generate a multi-turn conversation payload."""
        messages = [{"role": "system", "content": self._rng.choice(SYSTEM_PROMPTS)}]
        for i in range(turns):
            messages.append({
                "role":    "user",
                "content": self._rng.choice(USER_MESSAGES),
            })
            if i < turns - 1:
                messages.append({
                    "role":    "assistant",
                    "content": "This is a mock assistant response.",
                })
        return {
            "model":    self._rng.choice(MODELS),
            "messages": messages,
        }

    def embedding_payload(self, batch_size: int = 1) -> dict:
        """Generate a valid embeddings request."""
        inputs = [self._rng.choice(EMBEDDING_INPUTS) for _ in range(batch_size)]
        return {
            "model": self._rng.choice(MODELS),
            "input": inputs[0] if batch_size == 1 else inputs,
        }

    def batch_chat_payloads(self, n: int) -> list[dict]:
        return [self.chat_payload() for _ in range(n)]

    # ── Invalid / malformed payloads ─────────────────────────

    def malformed_missing_model(self) -> dict:
        return {"messages": [{"role": "user", "content": "Hello"}]}

    def malformed_empty_messages(self) -> dict:
        return {"model": "mock-gpt-4", "messages": []}

    def malformed_invalid_role(self) -> dict:
        return {
            "model":    "mock-gpt-4",
            "messages": [{"role": "bot", "content": "Hi"}],
        }

    def malformed_missing_content(self) -> dict:
        return {
            "model":    "mock-gpt-4",
            "messages": [{"role": "user"}],
        }

    def malformed_invalid_temperature(self) -> dict:
        return {
            "model":       "mock-gpt-4",
            "messages":    [{"role": "user", "content": "Hi"}],
            "temperature": 99.9,
        }

    def malformed_unknown_model(self) -> dict:
        return {
            "model":    "gpt-99-mega-ultra",
            "messages": [{"role": "user", "content": "Hi"}],
        }

    def all_malformed(self) -> list[dict]:
        """Return all malformed payload variants for negative testing."""
        return [
            self.malformed_missing_model(),
            self.malformed_empty_messages(),
            self.malformed_invalid_role(),
            self.malformed_missing_content(),
            self.malformed_invalid_temperature(),
            self.malformed_unknown_model(),
        ]
