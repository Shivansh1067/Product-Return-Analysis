# =============================================================================
# create_data_dictionary.py
# P5 — Data Dictionary Generator
# Project: Product Returns and Refund Analysis
# =============================================================================

import pandas as pd
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR     = os.path.join(PROJECT_ROOT, "data", "raw")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")
DOCS_DIR    = os.path.join(PROJECT_ROOT, "documentation")

# Load files
dfs = {
    "customers":   pd.read_csv(os.path.join(RAW_DIR, "customers.csv")),
    "products":    pd.read_csv(os.path.join(RAW_DIR, "products.csv")),
    "orders":      pd.read_csv(os.path.join(RAW_DIR, "orders.csv")),
    "order_items": pd.read_csv(os.path.join(RAW_DIR, "order_items.csv")),
    "returns":     pd.read_csv(os.path.join(RAW_DIR, "returns.csv")),
}

# =============================================================================
# Column definitions — based on actual columns + dataset README rules
# =============================================================================

definitions = {
    # --- CUSTOMERS ---
    ("customers", "customer_id"): {
        "description": "Unique identifier for each customer",
        "pk_fk": "Primary Key",
        "validation": "Must be unique; format CST-XXXXX",
        "required": "Required",
    },
    ("customers", "customer_name"): {
        "description": "Full name of the customer",
        "pk_fk": "",
        "validation": "Non-empty text",
        "required": "Required",
    },
    ("customers", "country"): {
        "description": "Country where the customer is located",
        "pk_fk": "",
        "validation": "Non-empty text; standard country name",
        "required": "Required",
    },
    ("customers", "region"): {
        "description": "Geographic sales region (e.g. Europe, Asia-Pacific)",
        "pk_fk": "",
        "validation": "Non-empty text",
        "required": "Required",
    },
    ("customers", "currency_code"): {
        "description": "ISO 4217 currency code for the customer's country (e.g. USD, EUR, INR)",
        "pk_fk": "",
        "validation": "3-letter ISO code",
        "required": "Required",
    },
    ("customers", "signup_date"): {
        "description": "Date the customer registered on the platform",
        "pk_fk": "",
        "validation": "Valid date; must be before first_order_date",
        "required": "Required",
    },
    ("customers", "acquisition_channel"): {
        "description": "Marketing channel through which the customer was acquired (e.g. Organic Search, Paid Search, Direct)",
        "pk_fk": "",
        "validation": "Non-empty categorical value",
        "required": "Required",
    },
    ("customers", "preferred_device"): {
        "description": "Device type most used by the customer (Desktop or Mobile)",
        "pk_fk": "",
        "validation": "One of: Desktop, Mobile",
        "required": "Required",
    },
    ("customers", "newsletter_opt_in"): {
        "description": "Whether the customer has opted in to newsletters (Yes or No)",
        "pk_fk": "",
        "validation": "One of: Yes, No",
        "required": "Required",
    },
    ("customers", "first_order_date"): {
        "description": "Date of the customer's first order; NULL if no orders have been placed yet",
        "pk_fk": "",
        "validation": "Valid date or NULL; must be on or after signup_date",
        "required": "Optional",
    },
    ("customers", "lifetime_orders"): {
        "description": "Total number of non-cancelled orders placed by the customer",
        "pk_fk": "",
        "validation": "Integer >= 0",
        "required": "Required",
    },
    ("customers", "lifetime_spend_usd"): {
        "description": "Total amount spent by the customer across all non-cancelled orders, in USD",
        "pk_fk": "",
        "validation": "Decimal >= 0",
        "required": "Required",
    },

    # --- PRODUCTS ---
    ("products", "product_id"): {
        "description": "Unique identifier for each product",
        "pk_fk": "Primary Key",
        "validation": "Must be unique; format PRD-XXXX",
        "required": "Required",
    },
    ("products", "product_name"): {
        "description": "Full name of the product including brand and ID suffix",
        "pk_fk": "",
        "validation": "Non-empty text",
        "required": "Required",
    },
    ("products", "category"): {
        "description": "Top-level product category (e.g. Apparel, Electronics)",
        "pk_fk": "",
        "validation": "Non-empty categorical value",
        "required": "Required",
    },
    ("products", "subcategory"): {
        "description": "Sub-category within the main category (e.g. Footwear, T-Shirts)",
        "pk_fk": "",
        "validation": "Non-empty categorical value",
        "required": "Required",
    },
    ("products", "brand"): {
        "description": "Brand name of the product",
        "pk_fk": "",
        "validation": "Non-empty text",
        "required": "Required",
    },
    ("products", "list_price_usd"): {
        "description": "Recommended retail price of the product in USD",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("products", "unit_cost_usd"): {
        "description": "Cost to the business per unit of the product in USD",
        "pk_fk": "",
        "validation": "Decimal > 0; must be less than list_price_usd",
        "required": "Required",
    },
    ("products", "weight_kg"): {
        "description": "Weight of the product in kilograms, used for shipping calculations",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("products", "launch_date"): {
        "description": "Date when the product was launched or made available for sale",
        "pk_fk": "",
        "validation": "Valid date",
        "required": "Required",
    },
    ("products", "is_active"): {
        "description": "Whether the product is currently available for sale (Yes or No)",
        "pk_fk": "",
        "validation": "One of: Yes, No",
        "required": "Required",
    },

    # --- ORDERS ---
    ("orders", "order_id"): {
        "description": "Unique identifier for each customer order",
        "pk_fk": "Primary Key",
        "validation": "Must be unique; format ORD-XXXXXX",
        "required": "Required",
    },
    ("orders", "customer_id"): {
        "description": "ID of the customer who placed the order",
        "pk_fk": "Foreign Key → customers.customer_id",
        "validation": "Must exist in customers.customer_id",
        "required": "Required",
    },
    ("orders", "order_date"): {
        "description": "Date the order was placed",
        "pk_fk": "",
        "validation": "Valid date; must be on or after customer signup_date",
        "required": "Required",
    },
    ("orders", "order_month"): {
        "description": "Year-month label of the order date (e.g. 2024-01), used for time-series analysis",
        "pk_fk": "",
        "validation": "Format YYYY-MM; derived from order_date",
        "required": "Required",
    },
    ("orders", "sales_channel"): {
        "description": "Sales channel through which the order was placed (e.g. Website, Mobile App)",
        "pk_fk": "",
        "validation": "Non-empty categorical value",
        "required": "Required",
    },
    ("orders", "device_type"): {
        "description": "Device used to place the order (Desktop or Mobile)",
        "pk_fk": "",
        "validation": "One of: Desktop, Mobile",
        "required": "Required",
    },
    ("orders", "payment_method"): {
        "description": "Payment method used for the order (e.g. Credit Card, PayPal)",
        "pk_fk": "",
        "validation": "Non-empty categorical value",
        "required": "Required",
    },
    ("orders", "shipping_country"): {
        "description": "Country to which the order was shipped",
        "pk_fk": "",
        "validation": "Non-empty text; standard country name",
        "required": "Required",
    },
    ("orders", "shipping_region"): {
        "description": "Geographic region to which the order was shipped (e.g. Europe, North America)",
        "pk_fk": "",
        "validation": "Non-empty text",
        "required": "Required",
    },
    ("orders", "currency_code"): {
        "description": "ISO 4217 currency code used for this order (e.g. USD, EUR)",
        "pk_fk": "",
        "validation": "3-letter ISO code",
        "required": "Required",
    },
    ("orders", "fx_rate_to_usd"): {
        "description": "Foreign exchange rate used to convert the order total from local currency to USD",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("orders", "items_count"): {
        "description": "Total number of items in the order; equals SUM(order_items.quantity) for that order",
        "pk_fk": "",
        "validation": "Integer >= 1",
        "required": "Required",
    },
    ("orders", "gross_amount_local"): {
        "description": "Total order value before discounts in local currency; equals SUM(line_total_local + line_discount_local)",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("orders", "discount_local"): {
        "description": "Total discount applied to the order in local currency; equals SUM(order_items.line_discount_local)",
        "pk_fk": "",
        "validation": "Decimal >= 0",
        "required": "Required",
    },
    ("orders", "shipping_fee_local"): {
        "description": "Shipping fee charged for the order in local currency",
        "pk_fk": "",
        "validation": "Decimal >= 0",
        "required": "Required",
    },
    ("orders", "tax_local"): {
        "description": "Tax amount charged for the order in local currency",
        "pk_fk": "",
        "validation": "Decimal >= 0",
        "required": "Required",
    },
    ("orders", "order_total_local"): {
        "description": "Final order total in local currency = gross_amount_local - discount_local + shipping_fee_local + tax_local",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("orders", "order_total_usd"): {
        "description": "Final order total converted to USD = order_total_local / fx_rate_to_usd",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("orders", "order_status"): {
        "description": "Current status of the order (e.g. Delivered, Cancelled). Returns only exist where status = Delivered",
        "pk_fk": "",
        "validation": "Non-empty categorical value; returns linked only to Delivered orders",
        "required": "Required",
    },
    ("orders", "delivery_days"): {
        "description": "Number of days from order placement to delivery; NULL if not yet delivered or cancelled",
        "pk_fk": "",
        "validation": "Integer >= 0 or NULL",
        "required": "Optional",
    },

    # --- ORDER ITEMS ---
    ("order_items", "order_item_id"): {
        "description": "Unique identifier for each line item within an order",
        "pk_fk": "Primary Key",
        "validation": "Must be unique; format ITM-XXXXXX",
        "required": "Required",
    },
    ("order_items", "order_id"): {
        "description": "ID of the parent order this line item belongs to",
        "pk_fk": "Foreign Key → orders.order_id",
        "validation": "Must exist in orders.order_id",
        "required": "Required",
    },
    ("order_items", "product_id"): {
        "description": "ID of the product on this order line",
        "pk_fk": "Foreign Key → products.product_id",
        "validation": "Must exist in products.product_id",
        "required": "Required",
    },
    ("order_items", "quantity"): {
        "description": "Number of units of the product ordered on this line",
        "pk_fk": "",
        "validation": "Integer >= 1; returns.quantity_returned must not exceed this",
        "required": "Required",
    },
    ("order_items", "unit_price_local"): {
        "description": "Price per unit of the product in local currency at time of order",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("order_items", "line_discount_local"): {
        "description": "Discount applied to this specific line in local currency",
        "pk_fk": "",
        "validation": "Decimal >= 0",
        "required": "Required",
    },
    ("order_items", "line_total_local"): {
        "description": "Line total in local currency = quantity × unit_price_local - line_discount_local",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("order_items", "line_total_usd"): {
        "description": "Line total converted to USD using the order's fx_rate_to_usd",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("order_items", "unit_cost_usd"): {
        "description": "Cost per unit to the business in USD (matches products.unit_cost_usd at time of order)",
        "pk_fk": "",
        "validation": "Decimal > 0",
        "required": "Required",
    },
    ("order_items", "line_profit_usd"): {
        "description": "Profit on this line in USD = line_total_usd - (quantity × unit_cost_usd)",
        "pk_fk": "",
        "validation": "Decimal; can be negative if discounts are large",
        "required": "Required",
    },
    ("order_items", "currency_code"): {
        "description": "ISO 4217 currency code used for local amounts on this line (matches parent order)",
        "pk_fk": "",
        "validation": "3-letter ISO code",
        "required": "Required",
    },

    # --- RETURNS ---
    ("returns", "return_id"): {
        "description": "Unique identifier for each return transaction",
        "pk_fk": "Primary Key",
        "validation": "Must be unique; format RET-XXXXXX",
        "required": "Required",
    },
    ("returns", "order_id"): {
        "description": "ID of the original order associated with this return",
        "pk_fk": "Foreign Key → orders.order_id",
        "validation": "Must exist in orders.order_id; linked order must have status = Delivered",
        "required": "Required",
    },
    ("returns", "order_item_id"): {
        "description": "ID of the specific order line item being returned",
        "pk_fk": "Foreign Key → order_items.order_item_id",
        "validation": "Must exist in order_items.order_item_id",
        "required": "Required",
    },
    ("returns", "product_id"): {
        "description": "ID of the product being returned",
        "pk_fk": "Foreign Key → products.product_id",
        "validation": "Must exist in products.product_id",
        "required": "Required",
    },
    ("returns", "customer_id"): {
        "description": "ID of the customer making the return",
        "pk_fk": "Foreign Key → customers.customer_id",
        "validation": "Must exist in customers.customer_id",
        "required": "Required",
    },
    ("returns", "return_date"): {
        "description": "Date the return was initiated by the customer",
        "pk_fk": "",
        "validation": "Valid date; must be on or after the original order_date",
        "required": "Required",
    },
    ("returns", "return_month"): {
        "description": "Year-month label of the return date (e.g. 2024-01), used for time-series analysis",
        "pk_fk": "",
        "validation": "Format YYYY-MM; derived from return_date",
        "required": "Required",
    },
    ("returns", "days_to_return"): {
        "description": "Number of days between the original order date and the return date",
        "pk_fk": "",
        "validation": "Integer >= 0",
        "required": "Required",
    },
    ("returns", "quantity_returned"): {
        "description": "Number of units returned; must not exceed the quantity on the original order line",
        "pk_fk": "",
        "validation": "Integer >= 1; must be <= order_items.quantity for the same order_item_id",
        "required": "Required",
    },
    ("returns", "return_reason"): {
        "description": "Customer-stated reason for the return (e.g. Wrong size or fit, Damaged on arrival)",
        "pk_fk": "",
        "validation": "Non-empty categorical value from predefined list",
        "required": "Required",
    },
    ("returns", "item_condition"): {
        "description": "Condition of the returned item when received (e.g. Damaged, Resellable)",
        "pk_fk": "",
        "validation": "Non-empty categorical value from predefined list",
        "required": "Required",
    },
    ("returns", "refund_amount_local"): {
        "description": "Refund amount issued to the customer in the original order's local currency",
        "pk_fk": "",
        "validation": "Decimal >= 0; must not exceed the order line total",
        "required": "Required",
    },
    ("returns", "refund_amount_usd"): {
        "description": "Refund amount converted to USD using the order's fx_rate_to_usd",
        "pk_fk": "",
        "validation": "Decimal >= 0",
        "required": "Required",
    },
    ("returns", "restocked"): {
        "description": "Whether the returned item was added back to inventory (Yes or No)",
        "pk_fk": "",
        "validation": "One of: Yes, No",
        "required": "Required",
    },
    ("returns", "currency_code"): {
        "description": "ISO 4217 currency code for the refund local amounts (matches original order currency)",
        "pk_fk": "",
        "validation": "3-letter ISO code",
        "required": "Required",
    },
}

# =============================================================================
# Build the data dictionary rows
# =============================================================================

dd_rows = []
for name, df in dfs.items():
    for col in df.columns:
        key = (name, col)
        meta = definitions.get(key, {})
        # Get sample values from actual data
        non_null = df[col].dropna()
        s1 = str(non_null.iloc[0]) if len(non_null) > 0 else ""
        s2 = str(non_null.iloc[1]) if len(non_null) > 1 else ""
        s3 = str(non_null.iloc[2]) if len(non_null) > 2 else ""

        dd_rows.append({
            "Table":            name,
            "Column":           col,
            "Data Type":        str(df[col].dtype),
            "Description":      meta.get("description", "Meaning requires verification from the dataset documentation."),
            "Example Value 1":  s1,
            "Example Value 2":  s2,
            "Example Value 3":  s3,
            "PK / FK":          meta.get("pk_fk", ""),
            "Validation Rule":  meta.get("validation", ""),
            "Required":         meta.get("required", "Required"),
            "Null Count":       int(df[col].isnull().sum()),
            "Unique Values":    int(df[col].nunique()),
        })

dd_df = pd.DataFrame(dd_rows)

# Save Excel
os.makedirs(REPORTS_DIR, exist_ok=True)
excel_path = os.path.join(REPORTS_DIR, "data_dictionary.xlsx")
with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    dd_df.to_excel(writer, sheet_name="Data_Dictionary", index=False)
    # Separate sheet per table
    for name in dfs.keys():
        subset = dd_df[dd_df["Table"] == name]
        subset.to_excel(writer, sheet_name=name, index=False)
print(f"Saved: {excel_path}")

# =============================================================================
# Save Markdown version
# =============================================================================

os.makedirs(DOCS_DIR, exist_ok=True)
md_path = os.path.join(DOCS_DIR, "Data_Dictionary.md")

table_order = ["customers", "products", "orders", "order_items", "returns"]

with open(md_path, "w", encoding="utf-8") as f:
    f.write("# Data Dictionary\n\n")
    f.write("**Project:** Product Returns and Refund Analysis  \n")
    f.write("**Dataset:** Global E-Commerce Orders & Returns 2024–2026  \n")
    f.write("**Publisher:** Prime Levels (prime-levels.com)  \n")
    f.write("**Type:** Synthetic  \n")
    f.write(f"**Generated:** {pd.Timestamp.today().strftime('%Y-%m-%d')}  \n\n")
    f.write("---\n\n")

    row_counts = {name: df.shape[0] for name, df in dfs.items()}
    col_counts  = {name: df.shape[1] for name, df in dfs.items()}

    for name in table_order:
        df = dfs[name]
        f.write(f"## Table: `{name}`\n\n")
        f.write(f"- **Rows:** {row_counts[name]:,}  \n")
        f.write(f"- **Columns:** {col_counts[name]}  \n\n")
        f.write("| Column | Data Type | PK / FK | Description | Example Value | Required | Validation Rule |\n")
        f.write("|--------|-----------|---------|-------------|---------------|----------|-----------------|\n")
        subset = dd_df[dd_df["Table"] == name]
        for _, row in subset.iterrows():
            f.write(
                f"| `{row['Column']}` "
                f"| {row['Data Type']} "
                f"| {row['PK / FK']} "
                f"| {row['Description']} "
                f"| {row['Example Value 1']} "
                f"| {row['Required']} "
                f"| {row['Validation Rule']} |\n"
            )
        f.write("\n---\n\n")

print(f"Saved: {md_path}")
print("Data dictionary creation complete.")
