"""test_api_payloads.py — 10 tests for ApiPayloadGenerator."""

import pytest
from src.generators.api_payloads import ApiPayloadGenerator


class TestApiPayloads:

    def test_valid_chat_payload_has_model(self, api_gen):
        payload = api_gen.chat_payload()
        assert "model" in payload
        assert payload["model"]

    def test_valid_chat_payload_has_messages(self, api_gen):
        payload = api_gen.chat_payload()
        assert "messages" in payload
        assert len(payload["messages"]) > 0

    def test_messages_have_role_and_content(self, api_gen):
        payload = api_gen.chat_payload()
        for msg in payload["messages"]:
            assert "role"    in msg
            assert "content" in msg

    def test_batch_correct_count(self, api_gen):
        batch = api_gen.batch_chat_payloads(15)
        assert len(batch) == 15

    def test_seed_deterministic(self):
        g1 = ApiPayloadGenerator(seed=42)
        g2 = ApiPayloadGenerator(seed=42)
        assert g1.chat_payload() == g2.chat_payload()

    def test_multi_turn_has_correct_structure(self, api_gen):
        payload = api_gen.multi_turn_payload(turns=3)
        assert "messages" in payload
        roles = [m["role"] for m in payload["messages"]]
        assert "user"      in roles
        assert "assistant" in roles

    def test_embedding_payload_has_input(self, api_gen):
        payload = api_gen.embedding_payload()
        assert "input" in payload
        assert payload["input"]

    def test_malformed_missing_model_has_no_model(self, api_gen):
        payload = api_gen.malformed_missing_model()
        assert "model" not in payload

    def test_malformed_empty_messages(self, api_gen):
        payload = api_gen.malformed_empty_messages()
        assert payload["messages"] == []

    def test_all_malformed_returns_six(self, api_gen):
        malformed = api_gen.all_malformed()
        assert len(malformed) == 6
