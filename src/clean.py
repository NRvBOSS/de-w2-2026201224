
import pandas as pd
import re
from pathlib import Path

DATA_DIR = Path("data")

orders = pd.read_csv(DATA_DIR / "orders_2026201224.csv")
customers = pd.read_json(
    DATA_DIR / "customers_2026201224.jsonl",
    lines=True
)

cleaning_log = []


def log_step(dataset, step, before, after, affected, reason):
    cleaning_log.append({
        "dataset": dataset,
        "step": step,
        "rows_before": before,
        "rows_after": after,
        "affected_rows": affected,
        "reason": reason
    })


# ==============================
# ORDERS CLEANING
# ==============================

print("=== ORDERS CLEANING ===")

before = len(orders)
orders = orders.drop_duplicates("order_id", keep="first")
log_step("orders", "Remove duplicates", before, len(orders),
         before - len(orders), "Order IDs must be unique.")

before = len(orders)
orders = orders.dropna(subset=["amount"])
log_step("orders", "Remove missing amounts", before, len(orders),
         before - len(orders), "Missing amounts cannot be reliably inferred.")

before = len(orders)
orders = orders[orders["amount"] >= 0].copy()
log_step("orders", "Remove negative amounts", before, len(orders),
         before - len(orders), "Negative order amounts are invalid.")

before = len(orders)
orders["order_date"] = pd.to_datetime(
    orders["order_date"],
    format="%d.%m.%Y",
    errors="coerce"
)
orders = orders.dropna(subset=["order_date"])
log_step("orders", "Remove invalid dates", before, len(orders),
         before - len(orders), "Invalid dates cannot be used in analysis.")

before = len(orders)
orders = orders[
    orders["order_date"] <= pd.Timestamp("2026-12-31")
].copy()
log_step("orders", "Remove future dates", before, len(orders),
         before - len(orders), "Dataset covers the year 2026.")

before = len(orders)
orders["status"] = orders["status"].str.strip().str.lower()
log_step("orders", "Normalize status", before, len(orders),
         before - len(orders), "Standardize status capitalization.")

q1 = orders["amount"].quantile(0.25)
q3 = orders["amount"].quantile(0.75)
iqr = q3 - q1
upper_bound = q3 + 1.5 * iqr

before = len(orders)
orders["is_outlier"] = orders["amount"] > upper_bound
outlier_count = int(orders["is_outlier"].sum())

log_step("orders", "Flag high IQR values", before, len(orders),
         outlier_count, "Retain high values; flag for investigation.")

# ==============================
# CUSTOMERS CLEANING
# ==============================

print("\n=== CUSTOMERS CLEANING ===")

# Remove whitespace
text_columns = ["city", "email", "phone"]
for column in text_columns:
    customers[column] = customers[column].astype("string").str.strip()

# Remove duplicate customer IDs, keeping most complete record
before = len(customers)
customers["_completeness"] = customers.notna().sum(axis=1)
customers = (
    customers.sort_values("_completeness", ascending=False)
    .drop_duplicates("customer_id", keep="first")
    .drop(columns="_completeness")
    .copy()
)
log_step("customers", "Remove duplicate IDs", before, len(customers),
         before - len(customers), "Keep the most complete customer record.")

# Normalize city names
city_mapping = {
    "baki": "Bakı",
    "baku": "Bakı",
    "gəncə": "Gəncə",
    "gence": "Gəncə",
    "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt",
    "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran",
    "lankaran": "Lənkəran"
}

before = len(customers)
old_cities = customers["city"].copy()
customers["city"] = (
    customers["city"].str.lower().map(city_mapping)
    .fillna(customers["city"])
)
changed = int((old_cities != customers["city"]).sum())

log_step("customers", "Normalize city names", before, len(customers),
         changed, "Standardize city spelling and capitalization.")

# Normalize Azerbaijani phone numbers
def normalize_phone(value):
    if pd.isna(value) or not str(value).strip():
        return pd.NA

    digits = re.sub(r"\D", "", str(value))

    if digits.startswith("994"):
        digits = digits[3:]
    elif digits.startswith("0"):
        digits = digits[1:]

    if len(digits) == 9:
        return "+994" + digits

    return pd.NA


before_missing = customers["phone"].isna().sum()
old_phones = customers["phone"].copy()
customers["phone"] = customers["phone"].apply(normalize_phone)
phone_changed = int((old_phones.fillna("") != customers["phone"].fillna("")).sum())

log_step("customers", "Normalize phone numbers", len(customers),
         len(customers), phone_changed,
         "Convert valid phone numbers to +994 format.")

# ==============================
# SAVE RESULTS
# ==============================

orders["order_date"] = orders["order_date"].dt.strftime("%Y-%m-%d")

orders.to_csv(DATA_DIR / "cleaned_orders.csv", index=False)

customers.to_json(
    DATA_DIR / "cleaned_customers.jsonl",
    orient="records",
    lines=True,
    force_ascii=False
)

log = pd.DataFrame(cleaning_log)
log.to_csv(DATA_DIR / "cleaning_log.csv", index=False)

# ==============================
# FINAL REPORT
# ==============================

print("\n=== CLEANING SUMMARY ===")
print("Orders:", len(orders))
print("Customers:", len(customers))
print("High IQR values retained:", outlier_count)

print("\n=== CLEANING LOG ===")
print(log.to_string(index=False))

print("\n=== FINAL QUALITY CHECK ===")
print("Duplicate order IDs:", orders["order_id"].duplicated().sum())
print("Duplicate customer IDs:", customers["customer_id"].duplicated().sum())
print("Missing amounts:", orders["amount"].isna().sum())
print("Negative amounts:", (orders["amount"] < 0).sum())
print("Unique cities:", customers["city"].nunique())
print("Phone format examples:")
print(customers["phone"].head(5).to_string(index=False))

print("\nCleaned datasets and cleaning log saved successfully.")