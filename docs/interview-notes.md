# Interview Notes — Synthetic Test Data Generator

## What I Built

A deterministic synthetic data generation framework with four generator types:
CustomerGenerator for realistic customer profiles, MlFeatureGenerator for ML
training data with configurable class imbalance and distribution shape,
ApiPayloadGenerator for LLM API request payloads and malformed variants, and
EdgeCaseGenerator for null, boundary, invalid type, special character, and
extreme numeric test cases.

All generators are seed-based for full reproducibility. A SchemaValidator
validates generated records against field-level contracts. A DataExporter
outputs CSV and JSON with metadata headers.

No third-party dependencies — everything built on Python stdlib.

## How I Would Explain It in an Interview

> "Test data is one of the hardest operational problems in QA. Real customer
> data can't be used in test environments for compliance reasons. Manually
> created data goes stale and misses edge cases. Randomly generated data
> isn't reproducible — a test that fails on Tuesday can't be reproduced on
> Wednesday because the data changed.
>
> I solved all three problems with this generator. It's seed-based, so the
> same seed always produces the exact same data — a failing test is always
> reproducible. It generates realistic-looking data with the right
> distributions — ages cluster around 40, incomes follow a log-normal shape.
> And it has a dedicated EdgeCaseGenerator that produces the specific inputs
> that break systems: SQL injection strings, null values in every field, values
> one unit above and below every boundary, infinite floats.
>
> For ML testing, the drifted batch feature is useful — it generates data from
> a shifted distribution, which lets you test your drift detection checks against
> data that you know has drifted and data that you know hasn't."

## Key Design Decisions Worth Discussing

**Why seed-based generation instead of random?**
Reproducibility is non-negotiable in QA. A test that found a bug must be
reproducible. Unseeded random generation means the same test passes some days
and fails others. Seeding guarantees every test run uses identical data.

**Why no Faker dependency?**
Faker is a great library, but it's a runtime dependency that must be installed,
version-pinned, and maintained. Building on stdlib makes the generator portable
to any Python 3.11 environment without pip install. It also means I understand
every line of the generation logic, which is important when explaining it.

**Why Box-Muller for Gaussian approximation?**
Python's random.gauss() exists, but I implemented Box-Muller explicitly to show
understanding of how normally distributed values are generated. It also gives
me a clamped variant that respects min/max bounds using rejection sampling.

**Why schema validation as a separate module?**
Generating data and validating it are separate concerns. The generator is the
source of truth for what the data should look like. The validator checks it
independently. If the generator has a bug, the validator catches it.

## What I Would Add Next

1. **CSV round-trip test** — export to CSV, re-import, validate that all values
   survived the serialisation/deserialisation cycle without type corruption
2. **Faker adapter** — optional Faker backend for richer name/address variation
   when Faker is available, falling back to the stdlib generator otherwise
3. **GDPR-compliant anonymiser** — given a real dataset, replace PII fields with
   synthetic equivalents while preserving statistical distributions
4. **OpenAPI-driven generation** — read an OpenAPI spec and auto-generate valid
   and invalid payloads for every endpoint without writing generator code
5. **pytest plugin** — expose generators as pytest fixtures via a plugin so teams
   can `pip install` the generator and use it directly in their test files
