# Power BI Report — Retail Sales Overview

`report_data.csv` is the flat file the report sits on top of (pre-aggregated by
region + category, as `fact_sales` would feed a Power BI dataset). No `.pbix`
is included since it's a binary format Claude Code can't author as text — for
the training, describe/sketch the report using this file as the data source.

## Intended report layout
- **Page 1 — Regional Overview**: card visuals for total revenue and total
  orders; bar chart of revenue by region; matrix of category x region.
- **Page 2 — Category Deep Dive**: revenue and quantity by category, filterable
  by region via a slicer.

## Suggested DAX measures
```
Total Revenue = SUM(report_data[total_revenue])
Total Orders  = SUM(report_data[total_orders])
Avg Order Value = DIVIDE([Total Revenue], [Total Orders])
```

## Where this fits in the pipeline
`pyspark/transform_sales.py` writes `fact_sales`-shaped output to
`powerbi/output/`. In a real environment, Power BI would connect directly to
the Fabric warehouse table (`schema/warehouse_schema.sql`) rather than a CSV;
the CSV here is a stand-in so the report is inspectable without a live
Fabric workspace.
