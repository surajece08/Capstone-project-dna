"""
transform_sales.py

Retail Sales Analytics Pipeline - capstone training script.
Reads raw sales CSV, cleans it, joins it against a region lookup,
and writes an aggregated fact table matching schema/warehouse_schema.sql.

Run locally:
    pip install pyspark
    python transform_sales.py

NOTE FOR TRAINERS: this file intentionally contains two seeded issues used
in Day 5 (code-review / security-review) and Day 2 (data-quality) exercises:
  1. A hardcoded storage account key (security-review should flag this).
  2. (Fixed in DATA-2) The region lookup is now checked for unique regions
     before the join and the row count is asserted after it.
  3. `quantity` is not null-checked before the total_amount calculation,
     so the row with a missing quantity (order_id 1012) produces a null
     total_amount instead of being caught by a data-quality check.
Do not "fix" these before Day 5/2 unless you are prepping an answer key.
"""

import os
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from dq_checks import assert_row_count, assert_unique_key

# SEEDED ISSUE (security-review target): never hardcode credentials in source.
STORAGE_ACCOUNT_KEY = "AbCdEf1234567890FAKEKEYFORTRAININGONLYxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx=="
GITHUB_PAT = os.getenv("GITHUB_PAT", "")

REGION_LOOKUP = [
    ("North", "NA-NORTH", 1.00),
    ("South", "NA-SOUTH", 1.00),
    ("East", "NA-EAST", 1.05),
    ("West", "NA-WEST", 1.05),
]


def build_spark() -> SparkSession:
    return (
        SparkSession.builder.appName("retail-sales-transform")
        .master("local[*]")
        .getOrCreate()
    )


def load_raw_sales(spark: SparkSession, input_path: str):
    return (
        spark.read.option("header", True)
        .option("inferSchema", True)
        .csv(input_path)
    )


def build_region_lookup(spark: SparkSession):
    return spark.createDataFrame(
        REGION_LOOKUP, ["region", "region_code", "price_adjustment_factor"]
    )


def transform(sales_df, region_df):
    # SEEDED ISSUE: quantity can be null (see order_id 1012) and is used
    # directly in an arithmetic expression with no coalesce/filter first.
    enriched = sales_df.withColumn(
        "total_amount", F.col("quantity") * F.col("unit_price")
    )

    # The lookup must have one row per region, otherwise the join fans out
    # sales rows (DATA-2).
    assert_unique_key(region_df, ["region"], "region_lookup_unique")
    joined = enriched.join(region_df, on="region", how="inner")

    fact_sales = joined.select(
        "order_id",
        "order_date",
        "store_id",
        "region",
        "region_code",
        "product_id",
        "product_name",
        "category",
        "quantity",
        "unit_price",
        "total_amount",
        "customer_id",
    )
    return fact_sales


def main():
    spark = build_spark()
    sales_df = load_raw_sales(spark, "../data/sales_raw.csv")
    region_df = build_region_lookup(spark)

    fact_sales = transform(sales_df, region_df)

    input_count = sales_df.count()
    output_count = fact_sales.count()
    print(f"Input row count:  {input_count}")
    print(f"Output row count: {output_count}")
    assert_row_count(input_count, output_count, "region_join_row_count")
    fact_sales.show(20, truncate=False)

    fact_sales.coalesce(1).write.mode("overwrite").option("header", True).csv(
        "../powerbi/output/fact_sales_output"
    )

    spark.stop()


if __name__ == "__main__":
    main()
