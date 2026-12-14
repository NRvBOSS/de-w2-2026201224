
import pandas as pd

orders_path = "data/orders_2026201224.csv"
customers_path = "data/customers_2026201224.jsonl"

orders = pd.read_csv(orders_path)
customers = pd.read_json(customers_path, lines=True)

parsed_dates = pd.to_datetime(
    orders["order_date"],
    format="%d.%m.%Y",
    errors="coerce"
)

missing_customers = orders[
    ~orders["customer_id"].isin(customers["customer_id"])
]

q1 = orders["amount"].quantile(0.25)
q3 = orders["amount"].quantile(0.75)
iqr = q3 - q1
lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr

# 1. Dataset overview
overview = pd.DataFrame({
    "Dataset": ["Orders", "Customers"],
    "Rows": [len(orders), len(customers)],
    "Columns": [orders.shape[1], customers.shape[1]],
    "Missing values": [
        orders.isna().sum().sum(),
        customers.isna().sum().sum()
    ],
    "Duplicate IDs": [
        orders["order_id"].duplicated().sum(),
        customers["customer_id"].duplicated().sum()
    ]
})

print("\n=== DATASET OVERVIEW ===")
print(overview.to_string(index=False))

# 2. Orders quality
order_checks = pd.DataFrame({
    "Check": [
        "Exact duplicate rows",
        "Negative amounts",
        "Invalid dates",
        "Dates after 2026",
        "Missing customer matches",
        "Unique orphan customer IDs",
        "IQR outliers",
        "Missing amounts"
    ],
    "Count": [
        orders.duplicated().sum(),
        (orders["amount"] < 0).sum(),
        parsed_dates.isna().sum(),
        (parsed_dates > pd.Timestamp("2026-12-31")).sum(),
        len(missing_customers),
        missing_customers["customer_id"].nunique(),
        ((orders["amount"] < lower_bound) |
         (orders["amount"] > upper_bound)).sum(),
        orders["amount"].isna().sum()
    ]
})

print("\n=== ORDERS QUALITY CHECKS ===")
print(order_checks.to_string(index=False))

# 3. Status distribution
print("\n=== ORDER STATUS ===")
print(orders["status"].value_counts().to_string())

# 4. Customer city variants
print("\n=== CUSTOMER CITY DISTRIBUTION ===")
print(customers["city"].value_counts().to_string())

# 5. Amount statistics
print("\n=== AMOUNT STATISTICS ===")
print(orders["amount"].describe().round(2).to_string())

# 6. Largest amounts
print("\n=== TOP 10 AMOUNTS ===")
print(
    orders.nlargest(10, "amount")[["order_id", "amount"]]
    .to_string(index=False)
)

# 7. Duplicate order and customer examples
print("\n=== DUPLICATE ORDER EXAMPLES ===")
print(
    orders[orders.duplicated("order_id", keep=False)]
    .head(5).to_string(index=False)
)

print("\n=== DUPLICATE CUSTOMER EXAMPLES ===")
print(
    customers[customers.duplicated("customer_id", keep=False)]
    .head(5).to_string(index=False)
)

# 8. IQR boundaries
print("\n=== IQR OUTLIER BOUNDARIES ===")
print(pd.DataFrame({
    "Metric": ["Q1", "Q3", "IQR", "Lower bound", "Upper bound"],
    "Value": [q1, q3, iqr, lower_bound, upper_bound]
}).to_string(index=False))
