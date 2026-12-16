"""Read-only MCP server over the CSV files in the repo's data/ directory."""

import csv
from collections import defaultdict
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
MAX_DUPLICATE_GROUPS = 50

mcp = MCPServer("sales-data")
READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=False)


def _available() -> dict[str, Path]:
    return {p.stem: p for p in sorted(DATA_DIR.glob("*.csv")) if p.is_file()}


def _load(name: str) -> tuple[list[str], list[dict[str, str]]]:
    # Names are looked up in a whitelist built from data/, never joined into a path.
    available = _available()
    if name not in available:
        raise ValueError(f"Unknown dataset {name!r}. Available: {sorted(available)}")
    with available[name].open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def _require_columns(columns: list[str], requested: list[str]) -> None:
    missing = [c for c in requested if c not in columns]
    if missing:
        raise ValueError(f"Unknown columns {missing}. Available: {columns}")


def _number(value: str | None) -> float | None:
    try:
        return float(value) if value not in (None, "") else None
    except ValueError:
        return None


@mcp.tool(annotations=READ_ONLY)
def list_datasets() -> list[dict]:
    """List the CSV datasets available in data/ with row counts and columns."""
    result = []
    for name in _available():
        columns, rows = _load(name)
        result.append({"name": name, "rows": len(rows), "columns": columns})
    return result


@mcp.tool(annotations=READ_ONLY)
def profile_dataset(name: str) -> dict:
    """Per-column profile: null/blank count, distinct count, and min/max for numeric columns."""
    columns, rows = _load(name)
    profile = {}
    for col in columns:
        values = [r[col] for r in rows]
        present = [v for v in values if v not in (None, "")]
        numbers = [n for n in map(_number, present) if n is not None]
        entry = {
            "null_count": len(values) - len(present),
            "distinct_count": len(set(present)),
        }
        if present and len(numbers) == len(present):
            entry["min"], entry["max"] = min(numbers), max(numbers)
        profile[col] = entry
    return {"name": name, "rows": len(rows), "columns": profile}


@mcp.tool(annotations=READ_ONLY)
def find_duplicates(name: str, key_columns: list[str]) -> dict:
    """Find rows sharing the same values in key_columns. Row numbers are 1-based data rows."""
    columns, rows = _load(name)
    if not key_columns:
        raise ValueError("key_columns must not be empty")
    _require_columns(columns, key_columns)

    groups = defaultdict(list)
    for i, row in enumerate(rows, start=1):
        groups[tuple(row[c] for c in key_columns)].append(i)
    dupes = [
        {"key": dict(zip(key_columns, key)), "count": len(idx), "row_numbers": idx}
        for key, idx in groups.items()
        if len(idx) > 1
    ]
    return {
        "name": name,
        "key_columns": key_columns,
        "duplicate_group_count": len(dupes),
        "groups": dupes[:MAX_DUPLICATE_GROUPS],
    }


@mcp.tool(annotations=READ_ONLY)
def sales_by(name: str, dimension: str) -> dict:
    """Aggregate orders, units and revenue (quantity * unit_price) grouped by a column.

    Rows with a missing quantity or unit_price are counted as orders but excluded from
    units/revenue, and reported in rows_missing_amount.
    """
    columns, rows = _load(name)
    _require_columns(columns, [dimension, "quantity", "unit_price"])

    totals = defaultdict(lambda: {"orders": 0, "units": 0.0, "revenue": 0.0})
    skipped = 0
    for row in rows:
        bucket = totals[row[dimension]]
        bucket["orders"] += 1
        qty, price = _number(row["quantity"]), _number(row["unit_price"])
        if qty is None or price is None:
            skipped += 1
            continue
        bucket["units"] += qty
        bucket["revenue"] += qty * price

    groups = [
        {dimension: key, "orders": v["orders"], "units": v["units"], "revenue": round(v["revenue"], 2)}
        for key, v in sorted(totals.items())
    ]
    return {"name": name, "dimension": dimension, "rows_missing_amount": skipped, "groups": groups}


if __name__ == "__main__":
    mcp.run("stdio")
