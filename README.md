# Synthetic Test Data Generator

![CI](https://github.com/guruambati/synthetic-test-data-generator/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Type](https://img.shields.io/badge/type-AI%20QA%20Portfolio-purple)

A **deterministic synthetic data generation framework** for QA engineers.
Generates fake customer profiles, ML feature sets, LLM API payloads, and
deliberate edge cases — all exportable to CSV and JSON.

Built as a portfolio project to demonstrate how QA engineers solve the test
data problem: realistic data that is safe to use in any environment, completely
reproducible, and specifically designed to trigger edge cases in the system
under test.

---

## Problem This Solves

| Test Data Problem | Consequence | This Generator Solves It |
|---|---|---|
| Using real PII in tests | Compliance violation, data breach | Fake but realistic names, emails, IDs |
| Non-deterministic test data | Flaky tests, can't reproduce failures | Seed-based generation |
| Missing edge cases | Bugs only found in production | Dedicated boundary + invalid data generators |
| Manual CSV/JSON creation | Time-consuming, error-prone | Schema-validated programmatic export |
| No negative test data | Only happy-path coverage | Invalid data with typed reasons |
| ML training data for tests | Hard to create realistic features | ML feature set generator with realistic distributions |

---

## Architecture

```mermaid
flowchart LR
    A[Seed] --> B[CustomerGenerator]
    A --> C[MlFeatureGenerator]
    A --> D[ApiPayloadGenerator]
    A --> E[EdgeCaseGenerator]
    B & C & D & E --> F[Generated Records]
    F --> G[SchemaValidator]
    G --> H{Valid?}
    H -- yes --> I[DataExporter]
    H -- no  --> J[Validation Report]
    I --> K[CSV file]
    I --> L[JSON file]
```

---

## Folder Structure

```
synthetic-test-data-generator/
├── .github/workflows/ci.yml
├── docs/
│   ├── interview-notes.md
│   └── resume-bullets.md
├── src/generators/
│   ├── customer.py         # Names, emails, phones, addresses, DOB, credit scores
│   ├── ml_features.py      # Numeric/categorical ML feature rows with label
│   ├── api_payloads.py     # LLM chat + embeddings request payloads
│   └── edge_cases.py       # Null, empty, overlength, invalid type, boundary
├── src/validators/
│   └── schema_validator.py # JSON-schema style validation of generated records
├── src/exporters/
│   └── data_exporter.py    # CSV + JSON export with metadata header
├── tests/                  # 6 test files, 62 tests
└── requirements.txt
```

---

## Setup

```bash
git clone https://github.com/guruambati/synthetic-test-data-generator.git
cd synthetic-test-data-generator
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Run Tests

```bash
pytest
pytest --cov=src --cov-report=term-missing
pytest tests/test_edge_cases.py -v
```

---

## Quick Example

```python
from src.generators.customer      import CustomerGenerator
from src.generators.edge_cases    import EdgeCaseGenerator
from src.validators.schema_validator import SchemaValidator
from src.exporters.data_exporter  import DataExporter

# Generate 100 realistic customer records (seed for reproducibility)
gen       = CustomerGenerator(seed=42)
customers = gen.generate_batch(100)

# Validate all records against schema
schema    = CustomerGenerator.SCHEMA
validator = SchemaValidator(schema)
results   = validator.validate_batch(customers)
print(f"Valid: {results.valid_count}/{results.total}")

# Export
exporter = DataExporter(customers)
exporter.to_csv("output/customers.csv")
exporter.to_json("output/customers.json")

# Generate edge cases for negative testing
edge_gen  = EdgeCaseGenerator()
bad_data  = edge_gen.null_records(schema_keys=["name", "email", "age"])
boundary  = edge_gen.boundary_values()
invalid   = edge_gen.invalid_types()
```

---

## Sample Test Output

```
tests/test_customer.py::TestCustomer::test_batch_correct_count               PASSED
tests/test_customer.py::TestCustomer::test_seed_produces_same_data           PASSED
tests/test_edge_cases.py::TestEdgeCases::test_null_records_have_nulls        PASSED
tests/test_edge_cases.py::TestEdgeCases::test_boundary_includes_extremes     PASSED
tests/test_schema_validator.py::TestSchema::test_valid_record_passes         PASSED
tests/test_schema_validator.py::TestSchema::test_missing_field_fails         PASSED
tests/test_exporter.py::TestExporter::test_csv_row_count_correct             PASSED
tests/test_exporter.py::TestExporter::test_json_valid_structure              PASSED

========== 62 passed in 0.71s ==========
```

---

## Tech Stack

Python 3.11 · pytest · dataclasses · csv · json · hashlib · random · datetime
Zero dependencies beyond stdlib — no Faker, no pandas required.
