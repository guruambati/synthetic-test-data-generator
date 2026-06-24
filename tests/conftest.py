"""conftest.py — shared fixtures for synthetic data generator tests."""

import pytest
from src.generators.customer     import CustomerGenerator
from src.generators.ml_features  import MlFeatureGenerator
from src.generators.api_payloads import ApiPayloadGenerator
from src.generators.edge_cases   import EdgeCaseGenerator
from src.validators.schema_validator import SchemaValidator
from src.exporters.data_exporter import DataExporter


@pytest.fixture
def customer_gen():
    return CustomerGenerator(seed=42)

@pytest.fixture
def ml_gen():
    return MlFeatureGenerator(seed=42, positive_rate=0.3)

@pytest.fixture
def api_gen():
    return ApiPayloadGenerator(seed=42)

@pytest.fixture
def edge_gen():
    return EdgeCaseGenerator()

@pytest.fixture
def customer_batch(customer_gen):
    return customer_gen.generate_batch(20)

@pytest.fixture
def ml_batch(ml_gen):
    return ml_gen.generate_batch(50)

@pytest.fixture
def customer_schema():
    return CustomerGenerator.SCHEMA

@pytest.fixture
def customer_validator(customer_schema):
    return SchemaValidator(customer_schema)

@pytest.fixture
def customer_exporter(customer_batch):
    return DataExporter(customer_batch, schema_name="customer")
