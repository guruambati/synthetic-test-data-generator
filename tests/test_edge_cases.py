"""test_edge_cases.py — 10 tests for EdgeCaseGenerator."""

import math
import pytest
from src.generators.edge_cases import EdgeCaseGenerator


class TestEdgeCases:

    def test_null_records_correct_count(self, edge_gen):
        keys    = ["name", "email", "age"]
        records = edge_gen.null_records(schema_keys=keys)
        assert len(records) == len(keys)

    def test_each_null_record_has_one_null(self, edge_gen):
        keys    = ["name", "email", "age"]
        records = edge_gen.null_records(schema_keys=keys)
        for record, key in zip(records, keys):
            assert record[key] is None

    def test_all_null_record(self, edge_gen):
        keys   = ["name", "age", "score"]
        record = edge_gen.all_null_record(schema_keys=keys)
        assert all(record[k] is None for k in keys)

    def test_boundary_values_includes_zero_age(self, edge_gen):
        cases   = edge_gen.boundary_values()
        zero    = [c for c in cases if c.field_name == "age" and c.value == 0]
        assert len(zero) == 1

    def test_boundary_values_includes_negative(self, edge_gen):
        cases    = edge_gen.boundary_values()
        negative = [c for c in cases if isinstance(c.value, (int, float))
                    and c.value < 0]
        assert len(negative) > 0

    def test_boundary_includes_extremes(self, edge_gen):
        cases  = edge_gen.boundary_values()
        values = [c.value for c in cases]
        assert 0 in values
        assert -1 in values

    def test_invalid_types_all_have_reason(self, edge_gen):
        cases = edge_gen.invalid_types()
        assert all(c.reason for c in cases)

    def test_special_chars_include_sql_injection(self, edge_gen):
        cases = edge_gen.special_characters()
        sql   = [c for c in cases if "SQL" in c.reason or "DROP" in c.reason]
        assert len(sql) > 0

    def test_extreme_numerics_include_inf(self, edge_gen):
        cases = edge_gen.extreme_numerics()
        infs  = [c for c in cases if isinstance(c.value, float)
                 and math.isinf(c.value)]
        assert len(infs) >= 2

    def test_all_edge_cases_returns_non_empty(self, edge_gen):
        all_cases = edge_gen.all_edge_cases()
        assert len(all_cases) > 30
        categories = {c.category for c in all_cases}
        assert "boundary"     in categories
        assert "invalid_type" in categories
        assert "special"      in categories
        assert "extreme"      in categories
