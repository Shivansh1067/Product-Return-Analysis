# =============================================================================
# inspect_dataset.py
# P4 — Dataset Inspection Script
# Project: Product Returns and Refund Analysis
# =============================================================================
# What this script does:
#   - Loads all 5 CSV files from data/raw/
#   - Reports rows, columns, data types, sample rows, missing values, duplicates
#   - Checks primary keys and foreign key relationships across tables
#   - Saves all findings to reports/dataset_profile.xlsx
# =============================================================================

import pandas as pd
import numpy as np
import os

# --- Paths ---
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")

# --- Load all CSV files ---
print("=" * 60)
print("LOADING CSV FILES")
print("=" * 60)

files = {
    "customers":   "customers.csv",
    "products":    "products.csv",
    "orders":      "orders.csv",
    "order_items": "order_items.csv",
    "returns":     "returns.csv",
}

dfs = {}
for name, filename in files.items():
    path = os.path.join(RAW_DIR, filename)
    df = pd.read_csv(path)
    dfs[name] = df
    print(f"  Loaded {filename}: {df.shape[0]:,} rows x {df.shape[1]} columns")

print()

# =============================================================================
# SECTION 1 — Per-Table Summary
# =============================================================================
print("=" * 60)
print("SECTION 1 — PER-TABLE SUMMARY")
print("=" * 60)

summary_rows = []

for name, df in dfs.items():
    print(f"\n--- TABLE: {name.upper()} ---")
    print(f"  Rows       : {df.shape[0]:,}")
    print(f"  Columns    : {df.shape[1]}")
    print(f"  Column list: {list(df.columns)}")
    print()
    print("  Data types:")
    for col in df.columns:
        print(f"    {col:<35} {str(df[col].dtype)}")
    print()
    print("  Missing values:")
    missing = df.isnull().sum()
    any_missing = False
    for col, count in missing.items():
        if count > 0:
            pct = round(count / len(df) * 100, 2)
            print(f"    {col:<35} {count:>6} missing  ({pct}%)")
            any_missing = True
    if not any_missing:
        print("    None")
    print()
    print("  Duplicate rows:", df.duplicated().sum())
    print()
    print("  Sample rows (first 5):")
    print(df.head(5).to_string(index=False))
    print()

    # Collect for Excel overview sheet
    summary_rows.append({
        "Table": name,
        "Rows": df.shape[0],
        "Columns": df.shape[1],
        "Column Names": ", ".join(df.columns),
        "Duplicate Rows": df.duplicated().sum(),
        "Total Missing Values": df.isnull().sum().sum(),
    })

# =============================================================================
# SECTION 2 — Key and Relationship Checks
# =============================================================================
print("=" * 60)
print("SECTION 2 — KEY AND RELATIONSHIP CHECKS")
print("=" * 60)

customers   = dfs["customers"]
products    = dfs["products"]
orders      = dfs["orders"]
order_items = dfs["order_items"]
returns     = dfs["returns"]

key_checks = []

def check_unique(df, col, table_label):
    total = len(df[col])
    unique = df[col].nunique()
    is_unique = total == unique
    status = "OK — unique" if is_unique else f"WARNING — {total - unique} duplicates"
    print(f"  [{table_label}] {col}: {status}")
    return {"Table": table_label, "Column": col, "Check": "Uniqueness", "Total": total,
            "Unique": unique, "Result": status}

def check_fk(parent_df, parent_col, child_df, child_col, parent_label, child_label):
    parent_keys = set(parent_df[parent_col].dropna())
    child_keys  = set(child_df[child_col].dropna())
    orphans = child_keys - parent_keys
    status = "OK — all match" if len(orphans) == 0 else f"WARNING — {len(orphans)} unmatched values"
    print(f"  FK {child_label}.{child_col} -> {parent_label}.{parent_col}: {status}")
    return {"FK": f"{child_label}.{child_col} -> {parent_label}.{parent_col}",
            "Orphan Count": len(orphans), "Result": status}

print("\n-- Primary Key Uniqueness --")
key_checks.append(check_unique(customers,   "customer_id",   "customers"))
key_checks.append(check_unique(products,    "product_id",    "products"))
key_checks.append(check_unique(orders,      "order_id",      "orders"))
key_checks.append(check_unique(order_items, "order_item_id", "order_items"))
key_checks.append(check_unique(returns,     "return_id",     "returns"))

fk_checks = []
print("\n-- Foreign Key Relationship Checks --")
fk_checks.append(check_fk(customers,   "customer_id", orders,      "customer_id", "customers",   "orders"))
fk_checks.append(check_fk(customers,   "customer_id", returns,     "customer_id", "customers",   "returns"))
fk_checks.append(check_fk(products,    "product_id",  order_items, "product_id",  "products",    "order_items"))
fk_checks.append(check_fk(products,    "product_id",  returns,     "product_id",  "products",    "returns"))
fk_checks.append(check_fk(orders,      "order_id",    order_items, "order_id",    "orders",      "order_items"))
fk_checks.append(check_fk(orders,      "order_id",    returns,     "order_id",    "orders",      "returns"))
fk_checks.append(check_fk(order_items, "order_item_id", returns,   "order_item_id","order_items","returns"))

# =============================================================================
# SECTION 3 — Return-Specific Checks
# =============================================================================
print()
print("=" * 60)
print("SECTION 3 — RETURN-SPECIFIC CHECKS")
print("=" * 60)

ret = returns.copy()

# Check 1: Returns only exist for delivered orders
print("\n-- Check: returns linked to 'Delivered' orders only --")
merged = ret.merge(orders[["order_id", "order_status"]], on="order_id", how="left")
non_delivered = merged[merged["order_status"] != "Delivered"]
print(f"  Returns linked to non-Delivered orders: {len(non_delivered)}")
if len(non_delivered) > 0:
    print(merged["order_status"].value_counts())

# Check 2: quantity_returned must be >= 1
print("\n-- Check: quantity_returned >= 1 --")
invalid_qty = ret[ret["quantity_returned"] < 1]
print(f"  Rows with quantity_returned < 1: {len(invalid_qty)}")

# Check 3: refund_amount_usd must be numeric and non-negative
print("\n-- Check: refund_amount_usd non-negative --")
neg_refund = ret[ret["refund_amount_usd"] < 0]
print(f"  Rows with negative refund_amount_usd: {len(neg_refund)}")

# Check 4: return_date range
print("\n-- Return date range --")
ret["return_date"] = pd.to_datetime(ret["return_date"], errors="coerce")
invalid_dates = ret["return_date"].isnull().sum()
print(f"  Invalid/unparseable return_date values: {invalid_dates}")
print(f"  Earliest return_date: {ret['return_date'].min()}")
print(f"  Latest  return_date : {ret['return_date'].max()}")

# Check 5: return_reason distribution
print("\n-- Return reasons --")
print(ret["return_reason"].value_counts().to_string())

# Check 6: quantity_returned vs order_items quantity
print("\n-- Check: quantity_returned <= ordered quantity --")
ret_vs_items = ret.merge(
    order_items[["order_item_id", "quantity"]],
    on="order_item_id",
    how="left",
    suffixes=("_ret", "_item")
)
# Some returns may not have a matching order_item_id; flag those too
no_match = ret_vs_items["quantity"].isnull().sum()
over_returned = ret_vs_items[
    ret_vs_items["quantity_returned"] > ret_vs_items["quantity"]
]
print(f"  Returns with no matching order_item_id: {no_match}")
print(f"  Returns where quantity_returned > ordered quantity: {len(over_returned)}")

# Check 7: Partial returns (multiple returns for same order_item_id)
print("\n-- Check: multiple returns per order_item_id (partial returns) --")
multi_returns = ret.groupby("order_item_id")["return_id"].count()
multi = multi_returns[multi_returns > 1]
print(f"  order_item_ids with more than 1 return record: {len(multi)}")

# =============================================================================
# SECTION 4 — Return Rate Formula Determination
# =============================================================================
print()
print("=" * 60)
print("SECTION 4 — RETURN RATE FORMULA")
print("=" * 60)

total_items_ordered = order_items["quantity"].sum()
total_items_returned = returns["quantity_returned"].sum()
item_level_return_rate = total_items_returned / total_items_ordered * 100

total_order_lines = len(order_items)
total_return_records = len(returns)
line_level_return_rate = total_return_records / total_order_lines * 100

total_orders = len(orders)
orders_with_return = returns["order_id"].nunique()
order_level_return_rate = orders_with_return / total_orders * 100

print(f"\n  Total items ordered (sum of quantity in order_items): {total_items_ordered:,}")
print(f"  Total items returned (sum of quantity_returned):       {total_items_returned:,}")
print(f"  Item-level return rate:  {item_level_return_rate:.2f}%")
print()
print(f"  Total order lines (rows in order_items): {total_order_lines:,}")
print(f"  Total return records (rows in returns):  {total_return_records:,}")
print(f"  Line-level return rate:  {line_level_return_rate:.2f}%")
print()
print(f"  Total orders:                            {total_orders:,}")
print(f"  Orders with at least one return:         {orders_with_return:,}")
print(f"  Order-level return rate: {order_level_return_rate:.2f}%")
print()
print("  RECOMMENDED FORMULA for this project:")
print("  Item-level return rate = SUM(quantity_returned) / SUM(quantity ordered) * 100")
print("  Reason: returns.csv has quantity_returned; order_items.csv has quantity.")
print("  This is the most accurate measure and avoids counting multi-item orders as one unit.")

# =============================================================================
# SECTION 5 — Missing Value Detail
# =============================================================================
print()
print("=" * 60)
print("SECTION 5 — MISSING VALUE DETAIL (ALL TABLES)")
print("=" * 60)

missing_detail = []
for name, df in dfs.items():
    for col in df.columns:
        count = df[col].isnull().sum()
        pct = round(count / len(df) * 100, 2)
        missing_detail.append({
            "Table": name,
            "Column": col,
            "Missing Count": count,
            "Missing %": pct,
            "Status": "OK" if count == 0 else "Has missing values"
        })
    has_any = any(r["Missing Count"] > 0 for r in missing_detail if r["Table"] == name)
    if not has_any:
        print(f"  {name}: No missing values")
    else:
        for r in missing_detail:
            if r["Table"] == name and r["Missing Count"] > 0:
                print(f"  {name}.{r['Column']}: {r['Missing Count']} missing ({r['Missing %']}%)")

# =============================================================================
# SAVE TO EXCEL — dataset_profile.xlsx
# =============================================================================
print()
print("=" * 60)
print("SAVING reports/dataset_profile.xlsx")
print("=" * 60)

os.makedirs(REPORTS_DIR, exist_ok=True)
out_path = os.path.join(REPORTS_DIR, "dataset_profile.xlsx")

with pd.ExcelWriter(out_path, engine="openpyxl") as writer:

    # Sheet 1: Dataset Overview
    overview = pd.DataFrame([
        ["Dataset Title",   "Global E-Commerce Orders & Returns 2024–2026"],
        ["Publisher",       "Prime Levels (prime-levels.com)"],
        ["Dataset Type",    "Synthetic"],
        ["Time Period",     "2024 – 2026"],
        ["Total Tables",    "5"],
        ["Total Rows",      f"{sum(df.shape[0] for df in dfs.values()):,}"],
        ["Total Columns",   f"{sum(df.shape[1] for df in dfs.values())}"],
        ["Inspection Date", pd.Timestamp.today().strftime("%Y-%m-%d")],
    ], columns=["Field", "Value"])
    overview.to_excel(writer, sheet_name="1_Dataset_Overview", index=False)

    # Sheet 2: Table Structure
    struct_rows = []
    for name, df in dfs.items():
        for col in df.columns:
            struct_rows.append({
                "Table": name,
                "Column": col,
                "Dtype": str(df[col].dtype),
                "Non-Null Count": df[col].notnull().sum(),
                "Null Count": df[col].isnull().sum(),
                "Unique Values": df[col].nunique(),
                "Sample Value 1": str(df[col].dropna().iloc[0]) if df[col].notnull().any() else "",
                "Sample Value 2": str(df[col].dropna().iloc[1]) if df[col].notnull().sum() > 1 else "",
                "Sample Value 3": str(df[col].dropna().iloc[2]) if df[col].notnull().sum() > 2 else "",
            })
    pd.DataFrame(struct_rows).to_excel(writer, sheet_name="2_Table_Structure", index=False)

    # Sheet 3: Missing Values
    pd.DataFrame(missing_detail).to_excel(writer, sheet_name="3_Missing_Values", index=False)

    # Sheet 4: Duplicate Records
    dup_rows = []
    for name, df in dfs.items():
        dup_count = df.duplicated().sum()
        dup_rows.append({
            "Table": name,
            "Total Rows": df.shape[0],
            "Duplicate Rows": dup_count,
            "Status": "OK — no duplicates" if dup_count == 0 else f"WARNING — {dup_count} duplicates"
        })
    pd.DataFrame(dup_rows).to_excel(writer, sheet_name="4_Duplicate_Records", index=False)

    # Sheet 5: Key and Relationship Checks
    pk_df = pd.DataFrame([
        {"Type": "Primary Key", "Table": r["Table"], "Column": r["Column"],
         "Total": r["Total"], "Unique": r["Unique"], "Result": r["Result"]}
        for r in key_checks
    ])
    fk_df = pd.DataFrame([
        {"Type": "Foreign Key", "Relationship": r["FK"],
         "Orphan Count": r["Orphan Count"], "Result": r["Result"]}
        for r in fk_checks
    ])
    pk_df.to_excel(writer, sheet_name="5_Key_Checks", index=False, startrow=0)
    fk_df.to_excel(writer, sheet_name="5_Key_Checks", index=False, startrow=len(pk_df) + 3)

    # Sheet 6: Data Quality Issues
    issues = []
    for name, df in dfs.items():
        dup_count = df.duplicated().sum()
        if dup_count > 0:
            issues.append({"Table": name, "Issue": "Duplicate rows", "Count": dup_count,
                           "Severity": "Medium", "Notes": "Review before cleaning"})
        for col in df.columns:
            cnt = df[col].isnull().sum()
            if cnt > 0:
                pct = round(cnt / len(df) * 100, 2)
                issues.append({"Table": name, "Issue": f"Missing values in '{col}'",
                               "Count": cnt, "Severity": "High" if pct > 10 else "Low",
                               "Notes": f"{pct}% missing"})
    # FK issues
    for r in fk_checks:
        if r["Orphan Count"] > 0:
            issues.append({"Table": "Cross-table", "Issue": f"Orphan FK — {r['FK']}",
                           "Count": r["Orphan Count"], "Severity": "High",
                           "Notes": "Child has values not in parent"})
    # Return checks
    if len(non_delivered) > 0:
        issues.append({"Table": "returns", "Issue": "Returns for non-Delivered orders",
                       "Count": len(non_delivered), "Severity": "High",
                       "Notes": "Per dataset rules, returns should only exist for Delivered orders"})
    if len(invalid_qty) > 0:
        issues.append({"Table": "returns", "Issue": "quantity_returned < 1",
                       "Count": len(invalid_qty), "Severity": "High", "Notes": "Invalid quantity"})
    if len(neg_refund) > 0:
        issues.append({"Table": "returns", "Issue": "Negative refund_amount_usd",
                       "Count": len(neg_refund), "Severity": "High", "Notes": "Refunds must be >= 0"})
    if invalid_dates > 0:
        issues.append({"Table": "returns", "Issue": "Invalid return_date values",
                       "Count": invalid_dates, "Severity": "High", "Notes": "Cannot be parsed as date"})
    if len(over_returned) > 0:
        issues.append({"Table": "returns", "Issue": "quantity_returned > ordered quantity",
                       "Count": len(over_returned), "Severity": "High",
                       "Notes": "Returned more than was ordered"})
    if not issues:
        issues.append({"Table": "All", "Issue": "No issues found", "Count": 0,
                       "Severity": "None", "Notes": "Dataset passed all checks"})
    pd.DataFrame(issues).to_excel(writer, sheet_name="6_Data_Quality_Issues", index=False)

print(f"  Saved: {out_path}")
print()
print("=" * 60)
print("INSPECTION COMPLETE")
print("=" * 60)
