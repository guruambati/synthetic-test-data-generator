"""test_ml_features.py — 10 tests for MlFeatureGenerator."""

import pytest
from src.generators.ml_features import MlFeatureGenerator


class TestMlFeatures:

    def test_batch_correct_count(self, ml_batch):
        assert len(ml_batch) == 50

    def test_seed_deterministic(self):
        g1 = MlFeatureGenerator(seed=7)
        g2 = MlFeatureGenerator(seed=7)
        assert g1.generate_batch(10) == g2.generate_batch(10)

    def test_all_fields_present(self, ml_batch):
        required = list(MlFeatureGenerator.SCHEMA.keys())
        for record in ml_batch:
            for f in required:
                assert f in record

    def test_age_within_bounds(self, ml_batch):
        for record in ml_batch:
            assert 18.0 <= record["feature_age"] <= 90.0

    def test_score_within_bounds(self, ml_batch):
        for record in ml_batch:
            assert 0.0 <= record["feature_score"] <= 1.0

    def test_feature_flag_binary(self, ml_batch):
        for record in ml_batch:
            assert record["feature_flag"] in (0, 1)

    def test_label_binary(self, ml_batch):
        for record in ml_batch:
            assert record["label"] in (0, 1)

    def test_category_valid(self, ml_batch):
        valid = {"A", "B", "C", "D"}
        for record in ml_batch:
            assert record["feature_category"] in valid

    def test_income_non_negative(self, ml_batch):
        for record in ml_batch:
            assert record["feature_income"] >= 0.0

    def test_drifted_batch_has_higher_age(self):
        gen       = MlFeatureGenerator(seed=42)
        normal    = gen.generate_batch(100)
        drifted   = gen.generate_drifted_batch(100, mean_shift=20.0)
        avg_norm  = sum(r["feature_age"] for r in normal)  / len(normal)
        avg_drift = sum(r["feature_age"] for r in drifted) / len(drifted)
        assert avg_drift > avg_norm
