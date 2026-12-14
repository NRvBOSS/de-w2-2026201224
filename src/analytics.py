
import pandas as pd

df = pd.read_csv("data/merged_data.csv")

df["order_date"] = pd.to_datetime(df["order_date"])

# 1. Completed orders: city x month revenue
completed = df[df["status"] == "completed"].copy()
completed["month"] = df["order_date"].dt.to_period("M").astype(str)

pivot = completed.pivot_table(
    index="city",
    columns="month",
    values="amount",
    aggfunc="sum",
    fill_value=0
)

pivot.to_csv("data/city_month_revenue.csv")

print("=== CITY x MONTH REVENUE ===")
print(pivot.to_string())

# Highest revenue city and month
city_revenue = completed.groupby("city")["amount"].sum()
month_revenue = completed.groupby("month")["amount"].sum()

print("\n=== TOP REVENUE RESULTS ===")
print("Highest revenue city:", city_revenue.idxmax())
print("City revenue:", round(city_revenue.max(), 2))

print("Highest revenue month:", month_revenue.idxmax())
print("Month revenue:", round(month_revenue.max(), 2))

# 2. Days between first and second order per customer
sorted_orders = df.sort_values(["customer_id", "order_date"])

first_two = (
    sorted_orders.groupby("customer_id")
    .head(2)
    .copy()
)

first_two["order_number"] = (
    first_two.groupby("customer_id").cumcount() + 1
)

first_two = first_two.pivot(
    index="customer_id",
    columns="order_number",
    values="order_date"
)

first_two = first_two.dropna(subset=[1, 2])

first_two["days_between"] = (
    first_two[2] - first_two[1]
).dt.days

median_days = first_two["days_between"].median()

first_two[["days_between"]].to_csv(
    "data/customer_order_intervals.csv"
)

print("\n=== CUSTOMER ORDER INTERVAL ===")
print("Customers with at least 2 orders:", len(first_two))
print("Median days between first and second order:", median_days)

print("\nAnalytics completed successfully.")
