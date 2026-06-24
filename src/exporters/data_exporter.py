"""
data_exporter.py
================
DataExporter — exports generated records to CSV and JSON.

Features:
  - Automatic header generation from first record keys
  - Metadata header in JSON (record count, generated_at, schema_name)
  - None → empty string mapping for CSV
  - Handles nested values via str() conversion
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class DataExporter:

    def __init__(self, records: list[dict],
                 schema_name: str = "unnamed"):
        self._records     = records
        self._schema_name = schema_name

    # ── CSV ───────────────────────────────────────────────────

    def to_csv(self, path: str = "output/data.csv") -> Path:
        """
        Export records to CSV.
        None values become empty strings.
        Non-scalar values are serialised with str().
        """
        if not self._records:
            raise ValueError("Cannot export empty records list")

        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)

        headers = list(self._records[0].keys())

        with open(output, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers,
                                    extrasaction="ignore")
            writer.writeheader()
            for record in self._records:
                row = {
                    k: ("" if v is None else str(v))
                    for k, v in record.items()
                }
                writer.writerow(row)

        return output

    # ── JSON ──────────────────────────────────────────────────

    def to_json(self, path: str = "output/data.json",
                indent: int = 2) -> Path:
        """
        Export records to JSON with metadata header.
        """
        if not self._records:
            raise ValueError("Cannot export empty records list")

        output = Path(path)
        output.parent.mkdir(parents=True, exist_ok=True)

        payload = {
            "metadata": {
                "generated_at":  datetime.now(timezone.utc).isoformat(),
                "schema_name":   self._schema_name,
                "record_count":  len(self._records),
                "fields":        list(self._records[0].keys()),
            },
            "records": self._records,
        }

        output.write_text(
            json.dumps(payload, indent=indent, default=str),
            encoding="utf-8"
        )
        return output

    # ── Subset helpers ────────────────────────────────────────

    def to_csv_subset(self, path: str, fields: list[str]) -> Path:
        """Export only a subset of fields to CSV."""
        subset = [{k: r.get(k) for k in fields} for r in self._records]
        return DataExporter(subset, self._schema_name).to_csv(path)

    def to_json_split(self, dir_path: str,
                       chunk_size: int = 100) -> list[Path]:
        """Split large datasets into multiple JSON files."""
        dir_out = Path(dir_path)
        dir_out.mkdir(parents=True, exist_ok=True)
        paths   = []
        for i in range(0, len(self._records), chunk_size):
            chunk    = self._records[i:i + chunk_size]
            filename = dir_out / f"chunk_{i // chunk_size:04d}.json"
            DataExporter(chunk, self._schema_name).to_json(str(filename))
            paths.append(filename)
        return paths

    @property
    def record_count(self) -> int:
        return len(self._records)

    @property
    def field_names(self) -> list[str]:
        return list(self._records[0].keys()) if self._records else []
