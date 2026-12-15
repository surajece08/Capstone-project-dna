# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is the **Retail Sales Analytics Pipeline** capstone project—a small, realistic D&A stack used for Claude Code training across Days 1–7. It demonstrates a complete flow: raw CSV → ADF orchestration → PySpark transformation → SQL warehouse → Power BI reporting.

The repo is intentionally simple enough to understand end-to-end in one sitting, but realistic enough to exercise meaningful code-review and security scenarios.

## Architecture

**Data Flow:**
```
data/sales_raw.csv 
  → adf/pipeline_ingest_sales.json (copy + validate)
  → pyspark/transform_sales.py (clean + join + aggregate)
  → schema/warehouse_schema.sql (fact_sales fact table)
  → powerbi/ (report consumption)
```

**Key responsibilities:**
- **[data/](data/)** – Raw source (sales_raw.csv)
- **[adf/](adf/)** – Azure Data Factory pipeline definition: copies CSV to staging, validates row count, triggers PySpark via Databricks Notebook activity
- **[pyspark/](pyspark/)** – PySpark script: reads staging CSV, calculates total_amount, joins region lookup, writes fact_sales to warehouse format
- **[schema/](schema/)** – SQL DDL for Fabric/SQL warehouse (fact_sales + dimension tables with foreign keys)
- **[powerbi/](powerbi/)** – Output staging for Power BI; consumes report_data.csv or fact_sales_output/

## Running the PySpark Transform

```bash
pip install pyspark
cd pyspark
python transform_sales.py
```

This reads `../data/sales_raw.csv`, performs the transform, and writes aggregated output to `../powerbi/output/fact_sales_output/`. The script prints row counts before and after the join (useful for validating correctness).

## Important: Seeded Training Issues

This repo **intentionally contains seeded issues** used as exercise targets on specific training days. When working on the codebase:

1. **Hardcoded storage account key** (`pyspark/transform_sales.py`, line 28, `STORAGE_ACCOUNT_KEY`)  
   Used by Day 5 `security-review` skill exercises. Never remove without understanding the training context.

2. **Unsafe region join** (`pyspark/transform_sales.py`, lines 30–36, `REGION_LOOKUP` duplicate "West" row)  
   The region lookup has duplicate entries, causing the inner join to fan out rows and inflate row counts. Used by Day 5 `code-review` and Day 6 capstone exercises.

3. **Missing null-check on quantity** (`pyspark/transform_sales.py`, line 65)  
   `order_id 1012` in sales_raw.csv has a missing quantity value; it passes through to `total_amount` calculation as null. Used by Day 2 data-quality check exercises.

4. **No row-count validation after join** (`pyspark/transform_sales.py`)  
   The script prints row counts but does not assert or fail if they don't match. Used by Day 3 "implement transform enhancement" exercises.

**Before fixing any of these:** verify whether a training day still depends on the original (unfixed) state. Trainers should provide participants a fresh copy per day.

## Extending or Modifying

- **Adding transformations:** Modify the `transform()` function in [pyspark/transform_sales.py](pyspark/transform_sales.py); ensure row counts are validated.
- **Adding dimensions or facts:** Update [schema/warehouse_schema.sql](schema/warehouse_schema.sql) first; then update PySpark output columns and the select() call.
- **Pipeline orchestration:** ADF pipeline is defined in [adf/pipeline_ingest_sales.json](adf/pipeline_ingest_sales.json); it assumes Databricks Notebook and Azure Blob Storage connectivity.

## Related Documentation

See [README.md](README.md) for a full project description and trainer notes on seeded issues.
