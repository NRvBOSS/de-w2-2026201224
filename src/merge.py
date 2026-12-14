
import pandas as pd

# Load cleaned datasets
orders = pd.read_csv("data/cleaned_orders.csv")
customers = pd.read_json(
    "data/cleaned_customers.jsonl",
    lines=True
)

print("=== DATA BEFORE MERGE ===")
print("Orders:", len(orders))
print("Customers:", len(customers))

# Merge datasets
merged = orders.merge(
    customers,
    on="customer_id",
    how="left",
    validate="many_to_one",
    indicator=True
)

# Check merge results
print("\n=== MERGE RESULTS ===")
print(merged["_merge"].value_counts())

matched = (merged["_merge"] == "both").sum()
unmatched = (merged["_merge"] == "left_only").sum()

print("\nMatched orders:", matched)
print("Unmatched orders:", unmatched)

# Show unmatched customer IDs
print("\n=== UNMATCHED CUSTOMER IDS ===")
print(
    merged.loc[
        merged["_merge"] == "left_only",
        "customer_id"
    ].nunique()
)

# Save unmatched orders separately
unmatched_orders = merged[merged["_merge"] == "left_only"].copy()
unmatched_orders.to_csv(
    "data/unmatched_orders.csv",
    index=False
)

# Keep matched records for further analysis
merged = merged[merged["_merge"] == "both"].copy()
merged = merged.drop(columns="_merge")

# Save merged dataset
merged.to_csv("data/merged_data.csv", index=False)

print("\n=== FINAL MERGED DATA ===")
print("Rows:", len(merged))
print("Columns:", len(merged.columns))
print("Missing customer IDs:", merged["customer_id"].isna().sum())

print("\nMerged dataset saved successfully.")
