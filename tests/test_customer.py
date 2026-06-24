"""test_customer.py — 12 tests for CustomerGenerator."""

import pytest
from src.generators.customer import CustomerGenerator


class TestCustomer:

    def test_batch_correct_count(self, customer_batch):
        assert len(customer_batch) == 20

    def test_seed_produces_same_data(self):
        g1 = CustomerGenerator(seed=99)
        g2 = CustomerGenerator(seed=99)
        assert g1.generate_batch(5) == g2.generate_batch(5)

    def test_different_seeds_different_data(self):
        g1 = CustomerGenerator(seed=1)
        g2 = CustomerGenerator(seed=2)
        assert g1.generate_batch(5) != g2.generate_batch(5)

    def test_all_required_fields_present(self, customer_batch):
        required = list(CustomerGenerator.SCHEMA.keys())
        for record in customer_batch:
            for field in required:
                assert field in record, f"Missing field: {field}"

    def test_email_contains_at(self, customer_batch):
        for record in customer_batch:
            assert "@" in record["email"]

    def test_age_within_range(self, customer_batch):
        for record in customer_batch:
            assert 18 <= record["age"] <= 80

    def test_credit_score_within_range(self, customer_batch):
        for record in customer_batch:
            assert 300 <= record["credit_score"] <= 850

    def test_account_balance_non_negative(self, customer_batch):
        for record in customer_batch:
            assert record["account_balance"] >= 0.0

    def test_subscription_plan_valid(self, customer_batch):
        valid = {"free", "basic", "pro", "enterprise"}
        for record in customer_batch:
            assert record["subscription_plan"] in valid

    def test_is_active_is_bool(self, customer_batch):
        for record in customer_batch:
            assert isinstance(record["is_active"], bool)

    def test_high_value_batch_enterprise(self):
        gen  = CustomerGenerator(seed=42)
        hvs  = gen.generate_high_value(5)
        assert all(r["subscription_plan"] == "enterprise" for r in hvs)
        assert all(r["is_active"] is True for r in hvs)

    def test_churned_batch_inactive(self):
        gen     = CustomerGenerator(seed=42)
        churned = gen.generate_churned(5)
        assert all(r["is_active"] is False for r in churned)
