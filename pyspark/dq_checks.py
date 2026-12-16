"""Data-quality checks for the sales pipeline.

Every check raises DataQualityError on failure. The error message always starts
with "DataQualityError[<check_name>]" so failures are easy to search in logs.
Messages carry counts only, never row values.
"""

from functools import reduce

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


class DataQualityError(Exception):
    """Raised when a data-quality check fails; lets the job fail."""

    def __init__(self, check_name: str, message: str):
        super().__init__(f"DataQualityError[{check_name}]: {message}")
        self.check_name = check_name


def assert_unique_key(df: DataFrame, keys: list[str], check_name: str) -> None:
    """Raise if any combination of `keys` appears more than once."""
    dup_keys = df.groupBy(*keys).count().filter(F.col("count") > 1).count()
    if dup_keys:
        raise DataQualityError(
            check_name, f"{dup_keys} duplicate key value(s) for keys {keys}"
        )


def assert_row_count(expected: int, actual: int, check_name: str) -> None:
    """Raise if the two row counts differ."""
    if expected != actual:
        raise DataQualityError(
            check_name, f"row count mismatch: expected {expected}, actual {actual}"
        )


def quarantine_nulls(
    df: DataFrame, cols: list[str], quarantine_path: str, check_name: str
) -> tuple[DataFrame, int]:
    """Write rows with a null in any of `cols` to `quarantine_path` (CSV).

    Returns (clean_df, quarantined_count). The path is overwritten each run so
    reruns are idempotent and never leave stale quarantined rows behind.
    """
    if not cols:
        raise DataQualityError(check_name, "no columns given to check for nulls")

    has_null = reduce(lambda a, b: a | b, (F.col(c).isNull() for c in cols))
    bad = df.filter(has_null).cache()
    try:
        count = bad.count()
        bad.write.mode("overwrite").option("header", True).csv(quarantine_path)
    finally:
        bad.unpersist()
    return df.filter(~has_null), count
