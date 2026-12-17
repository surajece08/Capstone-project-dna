"""Read-only MCP server over the CSV files in the repo's data/ directory."""
import csv
from collections import Counter
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

DATA_DIR = (Path(__file__).resolve().parents[2] / "data").resolve()

mcp = MCPServer("sales-data")
READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=False)


def _datasets() -> dict[str, Path]:
    """Whitelist: dataset name (file stem) -> csv file directly inside data/."""
    return {p.stem: p for p in sorted(DATA_DIR.glob("*.csv")) if p.is_file()}


def _load(name: str) -> tuple[list[str], list[dict[str, str]]]:
    path = _datasets().get(name)  # exact-match lookup; paths/traversal never match
    if path is None:
        raise ValueError(f"Unknown dataset {name!r}. Available: {list(_datasets())}")
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def _num(v: str | None) -> float | None:
    try:
        return float(v)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


@mcp.tool(annotations=READ_ONLY)
def list_datasets() -> list[dict]:
    """List available datasets with row counts and columns."""
    out = []
    for name in _datasets():
        cols, rows = _load(name)
        out.append({"name": name, "rows": len(rows), "columns": cols})
    return out


@mcp.tool(annotations=READ_ONLY)
def profile_dataset(name: str) -> dict:
    """Per-column profile: non-empty/null counts, distinct count, and min/max/mean for numeric columns."""
    cols, rows = _load(name)
    profile = {}
    for c in cols:
        vals = [r[c] for r in rows if r.get(c) not in (None, "")]
        nums = [n for n in map(_num, vals) if n is not None]
        info: dict = {
            "non_null": len(vals),
            "null": len(rows) - len(vals),
            "distinct": len(set(vals)),
        }
        if vals and len(nums) == len(vals):
            info.update(min=min(nums), max=max(nums), mean=round(sum(nums) / len(nums), 4))
        elif vals:
            info["top_values"] = Counter(vals).most_common(5)
        profile[c] = info
    return {"name": name, "rows": len(rows), "columns": profile}


@mcp.tool(annotations=READ_ONLY)
def find_duplicates(name: str, key_columns: list[str]) -> dict:
    """Find rows sharing the same values in key_columns."""
    cols, rows = _load(name)
    bad = [c for c in key_columns if c not in cols]
    if not key_columns or bad:
        raise ValueError(f"key_columns must be non-empty columns of {name}; invalid: {bad}. Columns: {cols}")
    groups: dict[tuple, list[int]] = {}
    for i, r in enumerate(rows, start=2):  # CSV line number (header is line 1)
        groups.setdefault(tuple(r[c] for c in key_columns), []).append(i)
    dups = [
        {"key": dict(zip(key_columns, k)), "count": len(lines), "csv_lines": lines}
        for k, lines in groups.items()
        if len(lines) > 1
    ]
    return {"name": name, "key_columns": key_columns, "duplicate_groups": len(dups), "duplicates": dups}


@mcp.tool(annotations=READ_ONLY)
def sales_by(name: str, dimension: str) -> list[dict]:
    """Total revenue (quantity * unit_price), units and order rows grouped by a column, highest revenue first."""
    cols, rows = _load(name)
    if dimension not in cols:
        raise ValueError(f"Unknown dimension {dimension!r}. Columns: {cols}")
    if not {"quantity", "unit_price"} <= set(cols):
        raise ValueError(f"{name} has no quantity/unit_price columns; cannot compute sales")
    agg: dict[str, dict] = {}
    for r in rows:
        q, p = _num(r["quantity"]), _num(r["unit_price"])
        if q is None or p is None:
            continue
        a = agg.setdefault(r[dimension], {"revenue": 0.0, "units": 0.0, "rows": 0})
        a["revenue"] += q * p
        a["units"] += q
        a["rows"] += 1
    return sorted(
        ({dimension: k, "revenue": round(a["revenue"], 2), "units": a["units"], "rows": a["rows"]} for k, a in agg.items()),
        key=lambda x: -x["revenue"],
    )


if __name__ == "__main__":
    mcp.run("stdio")
