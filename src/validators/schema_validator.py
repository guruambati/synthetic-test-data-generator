"""
schema_validator.py
===================
SchemaValidator — validates generated records against a schema definition.

Schema format (dict):
    {
        "field_name": {
            "type":     <python type>,
            "required": True | False,
            "min":      <numeric min>,         # optional
            "max":      <numeric max>,         # optional
            "min_len":  <string min length>,   # optional
            "max_len":  <string max length>,   # optional
            "contains": <substring check>,     # optional
            "allowed":  <set of valid values>, # optional
        }
    }
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ValidationError:
    field:   str
    value:   object
    reason:  str


@dataclass
class ValidationReport:
    total:       int
    valid_count: int
    error_count: int
    errors:      list[ValidationError] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        return self.error_count == 0

    @property
    def pass_rate(self) -> float:
        return self.valid_count / self.total if self.total else 0.0


class SchemaValidator:

    def __init__(self, schema: dict):
        self._schema = schema

    def validate_one(self, record: dict) -> list[ValidationError]:
        """
        Validate a single record against the schema.
        Returns a list of ValidationError (empty = valid).
        """
        errors = []

        for field_name, rules in self._schema.items():
            value    = record.get(field_name)
            required = rules.get("required", False)

            # Required check
            if required and (value is None or field_name not in record):
                errors.append(ValidationError(
                    field=field_name, value=value,
                    reason=f"'{field_name}' is required but missing or None"
                ))
                continue

            if value is None:
                continue   # optional field, already handled

            # Type check
            expected_type = rules.get("type")
            if expected_type and not isinstance(value, expected_type):
                # Allow int where float expected
                if not (expected_type == float and isinstance(value, int)):
                    errors.append(ValidationError(
                        field=field_name, value=value,
                        reason=(
                            f"'{field_name}' expected {expected_type.__name__}, "
                            f"got {type(value).__name__}"
                        )
                    ))
                    continue

            # Numeric range
            if "min" in rules and isinstance(value, (int, float)):
                if value < rules["min"]:
                    errors.append(ValidationError(
                        field=field_name, value=value,
                        reason=f"'{field_name}' value {value} < min {rules['min']}"
                    ))
            if "max" in rules and isinstance(value, (int, float)):
                if value > rules["max"]:
                    errors.append(ValidationError(
                        field=field_name, value=value,
                        reason=f"'{field_name}' value {value} > max {rules['max']}"
                    ))

            # String length
            if isinstance(value, str):
                if "min_len" in rules and len(value) < rules["min_len"]:
                    errors.append(ValidationError(
                        field=field_name, value=value,
                        reason=(
                            f"'{field_name}' length {len(value)} "
                            f"< min_len {rules['min_len']}"
                        )
                    ))
                if "max_len" in rules and len(value) > rules["max_len"]:
                    errors.append(ValidationError(
                        field=field_name, value=value,
                        reason=(
                            f"'{field_name}' length {len(value)} "
                            f"> max_len {rules['max_len']}"
                        )
                    ))
                if "contains" in rules and rules["contains"] not in value:
                    errors.append(ValidationError(
                        field=field_name, value=value,
                        reason=(
                            f"'{field_name}' must contain '{rules['contains']}'"
                        )
                    ))

            # Allowed values
            if "allowed" in rules and value not in rules["allowed"]:
                errors.append(ValidationError(
                    field=field_name, value=value,
                    reason=(
                        f"'{field_name}' value {value!r} "
                        f"not in allowed set {rules['allowed']}"
                    )
                ))

        return errors

    def validate_batch(self, records: list[dict]) -> ValidationReport:
        """Validate a list of records and return an aggregated report."""
        all_errors = []
        valid_count = 0

        for record in records:
            errors = self.validate_one(record)
            if errors:
                all_errors.extend(errors)
            else:
                valid_count += 1

        return ValidationReport(
            total       = len(records),
            valid_count = valid_count,
            error_count = len(records) - valid_count,
            errors      = all_errors,
        )
