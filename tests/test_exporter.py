"""test_exporter.py — 10 tests for DataExporter."""

import csv
import json
import pytest
from src.exporters.data_exporter import DataExporter


class TestExporter:

    def test_csv_creates_file(self, customer_exporter, tmp_path):
        path = tmp_path / "out.csv"
        customer_exporter.to_csv(str(path))
        assert path.exists()

    def test_csv_row_count_correct(self, customer_exporter, customer_batch, tmp_path):
        path = tmp_path / "out.csv"
        customer_exporter.to_csv(str(path))
        with open(path) as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == len(customer_batch)

    def test_csv_headers_match_fields(self, customer_exporter, customer_batch, tmp_path):
        path = tmp_path / "out.csv"
        customer_exporter.to_csv(str(path))
        with open(path) as f:
            reader = csv.DictReader(f)
            assert set(reader.fieldnames) == set(customer_batch[0].keys())

    def test_json_creates_file(self, customer_exporter, tmp_path):
        path = tmp_path / "out.json"
        customer_exporter.to_json(str(path))
        assert path.exists()

    def test_json_valid_structure(self, customer_exporter, tmp_path):
        path = tmp_path / "out.json"
        customer_exporter.to_json(str(path))
        data = json.loads(path.read_text())
        assert "metadata" in data
        assert "records"  in data

    def test_json_record_count_in_metadata(self, customer_exporter, customer_batch, tmp_path):
        path = tmp_path / "out.json"
        customer_exporter.to_json(str(path))
        data = json.loads(path.read_text())
        assert data["metadata"]["record_count"] == len(customer_batch)

    def test_json_schema_name_in_metadata(self, tmp_path):
        records  = [{"a": 1, "b": 2}]
        exporter = DataExporter(records, schema_name="my_schema")
        path     = tmp_path / "out.json"
        exporter.to_json(str(path))
        data = json.loads(path.read_text())
        assert data["metadata"]["schema_name"] == "my_schema"

    def test_csv_handles_none_values(self, tmp_path):
        records  = [{"name": "Alice", "age": None, "score": 0.9}]
        exporter = DataExporter(records)
        path     = tmp_path / "nulls.csv"
        exporter.to_csv(str(path))
        with open(path) as f:
            rows = list(csv.DictReader(f))
        assert rows[0]["age"] == ""   # None → empty string

    def test_empty_records_raises(self):
        with pytest.raises(ValueError, match="empty"):
            DataExporter([]).to_csv("/tmp/should_not_create.csv")

    def test_json_split_creates_multiple_files(self, customer_batch, tmp_path):
        exporter = DataExporter(customer_batch)
        paths    = exporter.to_json_split(str(tmp_path / "chunks"), chunk_size=7)
        # 20 records / 7 = 3 chunks
        assert len(paths) == 3
        assert all(p.exists() for p in paths)
