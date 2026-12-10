# Retail Sales Analytics Pipeline (Capstone Repo)

A small, synthetic retail sales project used across the Claude Code training
program (Day 1, 5, 6, 7). It mimics a typical D&A stack — CSV ingest, an ADF
pipeline, a PySpark transform, a Fabric/SQL warehouse schema, and a Power BI
report — small enough to read in one sitting, real enough to demo Claude Code
against.

## Structure
```
capstone-repo/
├── data/sales_raw.csv              raw source data
├── adf/pipeline_ingest_sales.json  ADF-shaped ingestion pipeline definition
├── pyspark/transform_sales.py      PySpark clean + transform + join script
├── schema/warehouse_schema.sql     Fabric/SQL warehouse DDL (fact + dims)
└── powerbi/                        report_data.csv + README describing the report
```

No `CLAUDE.md` is checked in on purpose — Day 1's live demo generates it via
`/init` in front of participants.

## Prerequisites
- Python 3.9 or later
- Java 11 or later (required by PySpark)
## Running the transform
```
pip install pyspark
cd pyspark
python transform_sales.py
```
Reads `../data/sales_raw.csv`, writes aggregated output to
`../powerbi/output/fact_sales_output/`.

---

## Instructor Notes — seeded issues (do not share this section with participants)

These are intentional, used as exercise targets on specific days. Give
participants a **fresh copy** of this repo per day that needs the original
(unfixed) state — don't let Day 3's fixes carry into Day 5's exercise.

| Issue | Where | Used on |
|---|---|---|
| Missing `quantity` value (order_id 1012) | `data/sales_raw.csv` | Day 2 (data-quality check plan) |
| Hardcoded storage account key | `pyspark/transform_sales.py`, `STORAGE_ACCOUNT_KEY` | Day 5 (`security-review` skill) |
| Region lookup has a duplicate "West" row, causing an unsafe join to fan out rows | `pyspark/transform_sales.py`, `REGION_LOOKUP` / `transform()` | Day 5 (`code-review` skill), Day 6 (capstone fix option) |
| No row-count validation after the join | `pyspark/transform_sales.py` | Day 3 (phase 2: "implement transform enhancement" can add this check) |

Reference these directly from each day's `trainer/demo-script.md` — don't
improvise different bugs on the fly, so timing stays predictable.
