____
import time
import pandas as pd
import polars as pl

ORDERS = "data/cleaned_orders.csv"
CUSTOMERS = "data/cleaned_customers.jsonl"


def pandas_pipeline():
    orders = pd.read_csv(ORDERS)
    customers = pd.read_json(CUSTOMERS, lines=True)

    orders["order_date"] = pd.to_datetime(orders["order_date"])
    orders["status"] = orders["status"].str.strip().str.lower()

    merged = orders.merge(customers, on="customer_id", how="inner")

    completed = merged[merged["status"] == "completed"].copy()
    completed["month"] = completed["order_date"].dt.strftime("%Y-%m")

    result = completed.pivot_table(
        index="city",
        columns="month",
        values="amount",
        aggfunc="sum",
        fill_value=0
    )

    return result.sort_index().sort_index(axis=1)


def polars_pipeline():
    orders = pl.scan_csv(ORDERS)
    customers = pl.scan_ndjson(CUSTOMERS)

    orders = orders.with_columns([
        pl.col("order_date").str.to_date("%Y-%m-%d", strict=False),
        pl.col("status").str.strip_chars().str.to_lowercase()
    ])

    merged = orders.join(
        customers,
        on="customer_id",
        how="inner"
    )

    result = (
        merged
        .filter(pl.col("status") == "completed")
        .with_columns(
            pl.col("order_date").dt.strftime("%Y-%m").alias("month")
        )
        .group_by(["city", "month"])
        .agg(pl.col("amount").sum())
        .collect()
    )

    return result.pivot(
        on="month",
        index="city",
        values="amount",
        aggregate_function="sum"
    ).fill_null(0).sort("city")


print("=== POLARS LAZY EXECUTION PLAN ===")
orders = pl.scan_csv(ORDERS)
customers = pl.scan_ndjson(CUSTOMERS)

plan = (
    orders
    .with_columns(
        pl.col("order_date").str.to_date("%Y-%m-%d", strict=False)
    )
    .join(customers, on="customer_id", how="inner")
    .filter(pl.col("status").str.to_lowercase() == "completed")
    .explain()
)

print(plan)

print("\n=== PERFORMANCE TEST ===")

pandas_times = []
polars_times = []

pandas_result = None
polars_result = None

for i in range(3):
    start = time.perf_counter()
    pandas_result = pandas_pipeline()
    pandas_times.append(time.perf_counter() - start)

    start = time.perf_counter()
    polars_result = polars_pipeline()
    polars_times.append(time.perf_counter() - start)

    print(f"Run {i + 1}:")
    print(f"  Pandas: {pandas_times[-1]:.4f} seconds")
    print(f"  Polars: {polars_times[-1]:.4f} seconds")

print("\n=== AVERAGE EXECUTION TIME ===")
pandas_avg = sum(pandas_times) / 3
polars_avg = sum(polars_times) / 3

print(f"Pandas average: {pandas_avg:.4f} seconds")
print(f"Polars average: {polars_avg:.4f} seconds")

if polars_avg < pandas_avg:
    print(f"Polars is {pandas_avg / polars_avg:.2f}x faster.")
else:
    print(f"Pandas is {polars_avg / pandas_avg:.2f}x faster.")

# Compare results
pandas_check = pandas_result.reset_index()
polars_check = polars_result.to_pandas()

pandas_check.columns.name = None
polars_check.columns.name = None

pandas_check = pandas_check.sort_values("city").reset_index(drop=True)
polars_check = polars_check.sort_values("city").reset_index(drop=True)

all_months = sorted(
    set(pandas_check.columns) | set(polars_check.columns)
)

pandas_check = pandas_check.reindex(columns=["city"] + all_months, fill_value=0)
polars_check = polars_check.reindex(columns=["city"] + all_months, fill_value=0)

pd.testing.assert_frame_equal(
    pandas_check,
    polars_check,
    check_dtype=False,
    check_exact=False,
    atol=0.01
)

print("\nResults are identical.")
print("Polars and Pandas comparison completed successfully.")
