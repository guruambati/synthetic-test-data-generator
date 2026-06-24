"""test_schema_validator.py — 10 tests for SchemaValidator."""

import pytest
from src.validators.schema_validator import SchemaValidator, ValidationReport


class TestSchemaValidator:

    def test_valid_batch_all_pass(self, customer_validator, customer_batch):
        report = customer_validator.validate_batch(customer_batch)
        assert report.valid_count == len(customer_batch)
        assert report.error_count == 0

    def test_missing_required_field_fails(self, customer_schema):
        validator = SchemaValidator(customer_schema)
        bad_record = {"first_name": "Alice"}   # many required fields missing
        errors = validator.validate_one(bad_record)
        assert len(errors) > 0
        field_names = [e.field for e in errors]
        assert "customer_id" in field_names

    def test_wrong_type_detected(self, customer_schema):
        validator  = SchemaValidator(customer_schema)
        bad_record = {k: "placeholder" for k in customer_schema}
        bad_record["age"] = "thirty"   # should be int
        errors = validator.validate_one(bad_record)
        age_errors = [e for e in errors if e.field == "age"]
        assert len(age_errors) > 0

    def test_value_below_min_fails(self, customer_schema):
        validator  = SchemaValidator(customer_schema)
        bad_record = {k: "x" for k in customer_schema}
        bad_record["age"]   = 5    # below min 18
        bad_record["email"] = "a@b.com"
        errors = validator.validate_one(bad_record)
        age_errors = [e for e in errors if e.field == "age"
                      and "min" in e.reason]
        assert len(age_errors) > 0

    def test_value_above_max_fails(self, customer_schema):
        validator  = SchemaValidator(customer_schema)
        bad_record = {k: "x" for k in customer_schema}
        bad_record["credit_score"] = 900   # above max 850
        bad_record["email"]        = "a@b.com"
        errors = validator.validate_one(bad_record)
        cs_errors = [e for e in errors if e.field == "credit_score"
                     and "max" in e.reason]
        assert len(cs_errors) > 0

    def test_invalid_allowed_value_fails(self, customer_schema):
        validator  = SchemaValidator(customer_schema)
        bad_record = {k: "x" for k in customer_schema}
        bad_record["subscription_plan"] = "diamond"
        bad_record["email"] = "a@b.com"
        errors = validator.validate_one(bad_record)
        plan_errors = [e for e in errors if e.field == "subscription_plan"]
        assert len(plan_errors) > 0

    def test_email_missing_at_fails(self, customer_schema):
        validator  = SchemaValidator(customer_schema)
        bad_record = {k: "placeholder" for k in customer_schema}
        bad_record["email"] = "noatsign.com"
        errors = validator.validate_one(bad_record)
        email_errors = [e for e in errors if e.field == "email"]
        assert len(email_errors) > 0

    def test_validation_report_structure(self, customer_validator, customer_batch):
        report = customer_validator.validate_batch(customer_batch)
        assert isinstance(report, ValidationReport)
        assert report.total == len(customer_batch)
        assert 0.0 <= report.pass_rate <= 1.0

    def test_pass_rate_is_one_for_valid_batch(self, customer_validator, customer_batch):
        report = customer_validator.validate_batch(customer_batch)
        assert report.pass_rate == 1.0

    def test_empty_batch_report(self, customer_validator):
        report = customer_validator.validate_batch([])
        assert report.total      == 0
        assert report.pass_rate  == 0.0
