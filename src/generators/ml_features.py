"""
ml_features.py
==============
MlFeatureGenerator — generates synthetic ML training/test data rows.

Produces realistic numeric and categorical features with configurable
class imbalance, noise, and distribution shapes.

Use cases:
  - Test data for model accuracy checks
  - Benchmark datasets for pipeline tests
  - Drift detection test sets (different distributions)
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, asdict


@dataclass
class MlFeatureRecord:
    """One row of ML training data."""
    row_id:          int
    feature_age:     float          # continuous, ~Normal(40, 12)
    feature_income:  float          # continuous, ~LogNormal
    feature_score:   float          # [0, 1]
    feature_category: str           # A / B / C / D
    feature_flag:    int            # 0 or 1
    feature_count:   int            # 0–50
    feature_ratio:   float          # 0.0–1.0
    label:           int            # 0 or 1

    def to_dict(self) -> dict:
        return asdict(self)


CATEGORIES = ["A", "B", "C", "D"]


class MlFeatureGenerator:

    SCHEMA = {
        "row_id":           {"type": int,   "required": True, "min": 0},
        "feature_age":      {"type": float, "required": True, "min": 18.0, "max": 90.0},
        "feature_income":   {"type": float, "required": True, "min": 0.0},
        "feature_score":    {"type": float, "required": True, "min": 0.0, "max": 1.0},
        "feature_category": {"type": str,   "required": True, "allowed": set(CATEGORIES)},
        "feature_flag":     {"type": int,   "required": True, "allowed": {0, 1}},
        "feature_count":    {"type": int,   "required": True, "min": 0, "max": 50},
        "feature_ratio":    {"type": float, "required": True, "min": 0.0, "max": 1.0},
        "label":            {"type": int,   "required": True, "allowed": {0, 1}},
    }

    def __init__(self, seed: int | None = None,
                 positive_rate: float = 0.3):
        """
        Args:
            seed:          random seed for reproducibility
            positive_rate: fraction of rows with label=1 (class imbalance)
        """
        self._rng           = random.Random(seed)
        self._positive_rate = positive_rate

    def generate_one(self, row_id: int) -> MlFeatureRecord:
        """Generate one ML feature row."""
        # Gaussian age approximation via Box-Muller
        age    = self._gauss(40.0, 12.0, lo=18.0, hi=90.0)

        # Log-normal income: exp(Normal(10.8, 0.6))
        income = math.exp(self._gauss(10.8, 0.6)) if True else 50000.0
        income = max(0.0, round(income, 2))

        label  = 1 if self._rng.random() < self._positive_rate else 0

        return MlFeatureRecord(
            row_id           = row_id,
            feature_age      = round(age, 2),
            feature_income   = round(income, 2),
            feature_score    = round(self._rng.uniform(0.0, 1.0), 4),
            feature_category = self._rng.choice(CATEGORIES),
            feature_flag     = self._rng.randint(0, 1),
            feature_count    = self._rng.randint(0, 50),
            feature_ratio    = round(self._rng.uniform(0.0, 1.0), 4),
            label            = label,
        )

    def generate_batch(self, n: int) -> list[dict]:
        return [self.generate_one(i).to_dict() for i in range(n)]

    def generate_drifted_batch(self, n: int,
                                mean_shift: float = 20.0) -> list[dict]:
        """
        Generate data from a shifted distribution (simulates production drift).
        feature_age mean is shifted by mean_shift.
        """
        records = []
        for i in range(n):
            rec = self.generate_one(i)
            rec.feature_age   = round(
                self._gauss(40.0 + mean_shift, 12.0, lo=18.0, hi=90.0), 2
            )
            rec.feature_income = round(rec.feature_income * 1.5, 2)
            records.append(rec.to_dict())
        return records

    def generate_imbalanced(self, n: int,
                             positive_rate: float = 0.05) -> list[dict]:
        """Generate severely imbalanced dataset (e.g. fraud detection)."""
        gen     = MlFeatureGenerator(seed=self._rng.randint(0, 9999),
                                      positive_rate=positive_rate)
        return gen.generate_batch(n)

    # ── Internal ──────────────────────────────────────────────

    def _gauss(self, mean: float, std: float,
               lo: float = float('-inf'),
               hi: float = float('inf')) -> float:
        """Clamped Gaussian using Box-Muller transform."""
        for _ in range(20):   # rejection sampling
            u1 = max(1e-10, self._rng.random())
            u2 = self._rng.random()
            z  = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
            v  = mean + std * z
            if lo <= v <= hi:
                return v
        return mean   # fallback to mean if rejection sampling fails
