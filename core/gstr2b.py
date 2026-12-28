"""Experimental GSTR-2B import adapter; unverified with real files.

The JSON mapping is a synthetic contract, not a certified GSTN schema.
Unsupported tables must be reviewed rather than silently discarded.
"""
from dataclasses import dataclass, field


@dataclass
class ImportEnvelope:
    documents: list[dict] = field(default_factory=list)
    unsupported_tables: list[str] = field(default_factory=list)
    source: str = "synthetic"
    verification: str = "unverified with real files"


def inspect_gstr2b(payload: dict) -> ImportEnvelope:
    """Inventory tables without guessing document fields or ITC eligibility."""
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ValueError("Expected a data object")
    result = ImportEnvelope()
    for table, rows in data.items():
        if not isinstance(rows, list):
            raise ValueError(f"Expected list for table {table}")
        if table != "b2b":
            result.unsupported_tables.append(table)
            continue
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Expected supplier object")
            result.documents.append({"table": table, "raw": row})
    return result
