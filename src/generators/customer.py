"""
customer.py
===========
CustomerGenerator — generates realistic synthetic customer profiles.

All generation is deterministic when a seed is provided.
Zero third-party dependencies — no Faker, no external data files.

Generated fields:
  customer_id, first_name, last_name, email, phone,
  date_of_birth, age, address, city, country,
  credit_score, account_balance, subscription_plan, is_active
"""

from __future__ import annotations

import random
import hashlib
from dataclasses import dataclass, field, asdict
from datetime import date, timedelta
from typing import Any


# ── Name pools ────────────────────────────────────────────────

FIRST_NAMES = [
    "Alice", "Bob", "Carol", "David", "Emma", "Frank", "Grace", "Henry",
    "Iris", "James", "Karen", "Leo", "Mia", "Nolan", "Olivia", "Peter",
    "Quinn", "Rachel", "Sam", "Tina", "Uma", "Victor", "Wendy", "Xavier",
    "Yara", "Zoe", "Arjun", "Priya", "Mohammed", "Fatima", "Chen", "Lin",
    "Guru", "Sanjay", "Deepa", "Raj", "Anita", "Vikram", "Neha", "Arun",
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Martinez",
    "Davis", "Wilson", "Anderson", "Taylor", "Thomas", "Moore", "Jackson",
    "White", "Harris", "Martin", "Thompson", "Young", "Lee", "Walker",
    "Hall", "Allen", "Patel", "Kumar", "Ambati", "Sharma", "Gupta",
    "Singh", "Reddy", "Nair", "Rao", "Chen", "Wang", "Kim", "Park",
]

CITIES = [
    "New York", "London", "San Francisco", "Hyderabad", "Bangalore",
    "Tokyo", "Sydney", "Berlin", "Toronto", "Singapore", "Dubai",
    "Mumbai", "Chennai", "Pune", "Austin", "Seattle", "Boston",
]

COUNTRIES = {
    "New York": "US", "San Francisco": "US", "Austin": "US",
    "Seattle": "US", "Boston": "US",
    "London": "GB",
    "Hyderabad": "IN", "Bangalore": "IN", "Mumbai": "IN",
    "Chennai": "IN", "Pune": "IN",
    "Tokyo": "JP",
    "Sydney": "AU",
    "Berlin": "DE",
    "Toronto": "CA",
    "Singapore": "SG",
    "Dubai": "AE",
}

PLANS = ["free", "basic", "pro", "enterprise"]

EMAIL_DOMAINS = ["example.com", "testmail.org", "qatest.net",
                  "mockdata.io", "synthetic.dev"]


@dataclass
class CustomerRecord:
    customer_id:       str
    first_name:        str
    last_name:         str
    email:             str
    phone:             str
    date_of_birth:     str          # ISO 8601
    age:               int
    city:              str
    country:           str
    credit_score:      int          # 300–850
    account_balance:   float
    subscription_plan: str
    is_active:         bool

    def to_dict(self) -> dict:
        return asdict(self)


class CustomerGenerator:

    SCHEMA = {
        "customer_id":       {"type": str,   "required": True},
        "first_name":        {"type": str,   "required": True,  "min_len": 1},
        "last_name":         {"type": str,   "required": True,  "min_len": 1},
        "email":             {"type": str,   "required": True,  "contains": "@"},
        "phone":             {"type": str,   "required": True},
        "date_of_birth":     {"type": str,   "required": True},
        "age":               {"type": int,   "required": True,  "min": 18, "max": 100},
        "city":              {"type": str,   "required": True},
        "country":           {"type": str,   "required": True,  "min_len": 2, "max_len": 2},
        "credit_score":      {"type": int,   "required": True,  "min": 300, "max": 850},
        "account_balance":   {"type": float, "required": True,  "min": 0.0},
        "subscription_plan": {"type": str,   "required": True,
                              "allowed": set(PLANS)},
        "is_active":         {"type": bool,  "required": True},
    }

    def __init__(self, seed: int | None = None):
        self._rng = random.Random(seed)

    def generate_one(self, customer_id: int | None = None) -> CustomerRecord:
        """Generate a single realistic customer record."""
        first   = self._rng.choice(FIRST_NAMES)
        last    = self._rng.choice(LAST_NAMES)
        city    = self._rng.choice(CITIES)
        country = COUNTRIES.get(city, "US")

        # Age 18–80, DOB derived from age
        age     = self._rng.randint(18, 80)
        dob     = date.today() - timedelta(days=age * 365 + self._rng.randint(0, 364))

        cid     = customer_id if customer_id is not None \
                  else self._rng.randint(100000, 999999)

        email   = (
            f"{first.lower()}.{last.lower()}"
            f"{self._rng.randint(1, 999)}"
            f"@{self._rng.choice(EMAIL_DOMAINS)}"
        )

        phone   = (
            f"+1-{self._rng.randint(200, 999)}-"
            f"{self._rng.randint(100, 999)}-"
            f"{self._rng.randint(1000, 9999)}"
        )

        return CustomerRecord(
            customer_id       = f"CUST-{cid:06d}",
            first_name        = first,
            last_name         = last,
            email             = email,
            phone             = phone,
            date_of_birth     = dob.isoformat(),
            age               = age,
            city              = city,
            country           = country,
            credit_score      = self._rng.randint(300, 850),
            account_balance   = round(self._rng.uniform(0.0, 50000.0), 2),
            subscription_plan = self._rng.choice(PLANS),
            is_active         = self._rng.random() > 0.15,  # 85% active
        )

    def generate_batch(self, n: int) -> list[dict]:
        """Generate n customer records as a list of dicts."""
        return [self.generate_one(i + 1).to_dict() for i in range(n)]

    def generate_high_value(self, n: int = 10) -> list[dict]:
        """Generate n high-value customers (enterprise plan, high balance)."""
        records = []
        for i in range(n):
            rec = self.generate_one(10000 + i)
            rec.subscription_plan = "enterprise"
            rec.credit_score      = self._rng.randint(720, 850)
            rec.account_balance   = round(self._rng.uniform(10000.0, 50000.0), 2)
            rec.is_active         = True
            records.append(rec.to_dict())
        return records

    def generate_churned(self, n: int = 10) -> list[dict]:
        """Generate n churned (inactive) customers."""
        records = []
        for i in range(n):
            rec = self.generate_one(20000 + i)
            rec.is_active         = False
            rec.subscription_plan = self._rng.choice(["free", "basic"])
            records.append(rec.to_dict())
        return records
