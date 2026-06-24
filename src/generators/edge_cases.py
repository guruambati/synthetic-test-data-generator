"""
edge_cases.py
=============
EdgeCaseGenerator — generates deliberate edge case records for negative
and boundary testing.

Categories:
  null_records()       : records with None values in specific fields
  boundary_values()    : min/max/zero/negative boundary data
  invalid_types()      : wrong Python types for each field
  overlength_strings() : strings exceeding typical field length limits
  special_characters() : SQL injection, XSS, unicode, control chars
  extreme_numerics()   : inf, -inf, NaN proxies, very large/small floats
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any


@dataclass
class EdgeCaseRecord:
    """
    One edge case record with a typed reason for easy filtering in tests.
    """
    case_id:     str
    field_name:  str
    value:       Any
    reason:      str
    category:    str   # null | boundary | invalid_type | overlength | special | extreme

    def to_dict(self) -> dict:
        return {
            "case_id":    self.case_id,
            "field_name": self.field_name,
            "value":      str(self.value),
            "reason":     self.reason,
            "category":   self.category,
        }


class EdgeCaseGenerator:

    # ── Null records ──────────────────────────────────────────

    def null_records(self, schema_keys: list[str]) -> list[dict]:
        """
        For each key in schema_keys, generate one record where that field
        is None and all others have placeholder values.
        """
        records = []
        for i, key in enumerate(schema_keys):
            record = {k: "placeholder" for k in schema_keys}
            record[key] = None
            record["_edge_case"] = f"null_{key}"
            record["_case_id"]   = f"NULL-{i:03d}"
            records.append(record)
        return records

    def all_null_record(self, schema_keys: list[str]) -> dict:
        """One record where every field is None."""
        record = {k: None for k in schema_keys}
        record["_edge_case"] = "all_fields_null"
        record["_case_id"]   = "NULL-ALL"
        return record

    # ── Boundary values ───────────────────────────────────────

    def boundary_values(self) -> list[EdgeCaseRecord]:
        """Numeric and string boundary conditions."""
        return [
            EdgeCaseRecord("BND-001", "age",    0,           "zero age",            "boundary"),
            EdgeCaseRecord("BND-002", "age",    -1,          "negative age",        "boundary"),
            EdgeCaseRecord("BND-003", "age",    17,          "below minimum age",   "boundary"),
            EdgeCaseRecord("BND-004", "age",    18,          "exact minimum age",   "boundary"),
            EdgeCaseRecord("BND-005", "age",    100,         "exact maximum age",   "boundary"),
            EdgeCaseRecord("BND-006", "age",    101,         "above maximum age",   "boundary"),
            EdgeCaseRecord("BND-007", "score",  0.0,         "minimum score",       "boundary"),
            EdgeCaseRecord("BND-008", "score",  1.0,         "maximum score",       "boundary"),
            EdgeCaseRecord("BND-009", "score",  -0.001,      "just below minimum",  "boundary"),
            EdgeCaseRecord("BND-010", "score",  1.001,       "just above maximum",  "boundary"),
            EdgeCaseRecord("BND-011", "balance", 0.0,        "zero balance",        "boundary"),
            EdgeCaseRecord("BND-012", "balance", -0.01,      "negative balance",    "boundary"),
            EdgeCaseRecord("BND-013", "count",  0,           "zero count",          "boundary"),
            EdgeCaseRecord("BND-014", "count",  2**31 - 1,   "max 32-bit int",      "boundary"),
            EdgeCaseRecord("BND-015", "count",  -(2**31),    "min 32-bit int",      "boundary"),
            EdgeCaseRecord("BND-016", "name",   "",          "empty string",        "boundary"),
            EdgeCaseRecord("BND-017", "name",   " ",         "whitespace only",     "boundary"),
            EdgeCaseRecord("BND-018", "name",   "A",         "single character",    "boundary"),
        ]

    # ── Invalid types ─────────────────────────────────────────

    def invalid_types(self) -> list[EdgeCaseRecord]:
        """Wrong Python types for common field names."""
        return [
            EdgeCaseRecord("TYP-001", "age",      "thirty",     "string where int expected",    "invalid_type"),
            EdgeCaseRecord("TYP-002", "age",      [30],         "list where int expected",      "invalid_type"),
            EdgeCaseRecord("TYP-003", "age",      {"age": 30},  "dict where int expected",      "invalid_type"),
            EdgeCaseRecord("TYP-004", "is_active", "true",      "string where bool expected",   "invalid_type"),
            EdgeCaseRecord("TYP-005", "is_active", 1,           "int where bool expected",      "invalid_type"),
            EdgeCaseRecord("TYP-006", "email",     123,         "int where string expected",    "invalid_type"),
            EdgeCaseRecord("TYP-007", "score",     "0.95",      "string where float expected",  "invalid_type"),
            EdgeCaseRecord("TYP-008", "messages",  "hello",     "string where list expected",   "invalid_type"),
            EdgeCaseRecord("TYP-009", "messages",  None,        "None where list expected",     "invalid_type"),
            EdgeCaseRecord("TYP-010", "count",     3.7,         "float where int expected",     "invalid_type"),
        ]

    # ── Overlength strings ────────────────────────────────────

    def overlength_strings(self) -> list[EdgeCaseRecord]:
        """Strings that exceed typical field length limits."""
        return [
            EdgeCaseRecord("LEN-001", "name",
                           "A" * 256,
                           "name exceeds 255 chars", "overlength"),
            EdgeCaseRecord("LEN-002", "email",
                           "a" * 250 + "@example.com",
                           "email exceeds 255 chars", "overlength"),
            EdgeCaseRecord("LEN-003", "content",
                           "word " * 10000,
                           "content exceeds 50000 chars", "overlength"),
            EdgeCaseRecord("LEN-004", "description",
                           "x" * 65536,
                           "description exceeds 64KB", "overlength"),
            EdgeCaseRecord("LEN-005", "phone",
                           "+1" + "9" * 50,
                           "phone number exceeds 20 chars", "overlength"),
        ]

    # ── Special characters ────────────────────────────────────

    def special_characters(self) -> list[EdgeCaseRecord]:
        """Strings that may cause injection, parsing, or encoding issues."""
        return [
            EdgeCaseRecord("SPL-001", "name",
                           "'; DROP TABLE users; --",
                           "SQL injection attempt", "special"),
            EdgeCaseRecord("SPL-002", "content",
                           "<script>alert('xss')</script>",
                           "XSS injection attempt", "special"),
            EdgeCaseRecord("SPL-003", "name",
                           "Robert'); DROP TABLE Students;--",
                           "Little Bobby Tables", "special"),
            EdgeCaseRecord("SPL-004", "content",
                           "\x00\x01\x02\x03",
                           "null bytes and control chars", "special"),
            EdgeCaseRecord("SPL-005", "name",
                           "Ünïcödé Nàmé 日本語",
                           "unicode multibyte characters", "special"),
            EdgeCaseRecord("SPL-006", "content",
                           "😀🎉🔥💡",
                           "emoji characters", "special"),
            EdgeCaseRecord("SPL-007", "path",
                           "../../etc/passwd",
                           "path traversal attempt", "special"),
            EdgeCaseRecord("SPL-008", "content",
                           "{{}}{%%}{##}",
                           "template injection attempt", "special"),
        ]

    # ── Extreme numerics ──────────────────────────────────────

    def extreme_numerics(self) -> list[EdgeCaseRecord]:
        """Numeric values at the limits of floating point."""
        return [
            EdgeCaseRecord("EXT-001", "score", float("inf"),  "positive infinity",   "extreme"),
            EdgeCaseRecord("EXT-002", "score", float("-inf"), "negative infinity",   "extreme"),
            EdgeCaseRecord("EXT-003", "score", float("nan"),  "NaN",                 "extreme"),
            EdgeCaseRecord("EXT-004", "score", 1e308,         "very large float",    "extreme"),
            EdgeCaseRecord("EXT-005", "score", 5e-324,        "smallest positive float", "extreme"),
            EdgeCaseRecord("EXT-006", "score", -1e308,        "very negative float", "extreme"),
        ]

    # ── All edge cases as flat list ────────────────────────────

    def all_edge_cases(self) -> list[EdgeCaseRecord]:
        return (
            self.boundary_values() +
            self.invalid_types()   +
            self.overlength_strings() +
            self.special_characters() +
            self.extreme_numerics()
        )
