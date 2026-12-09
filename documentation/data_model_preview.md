# Data Model Preview

**Project:** Product Returns and Refund Analysis  
**Dataset:** Global E-Commerce Orders & Returns 2024–2026  
**Stage:** P4 / P5 — Dataset Inspection  
**Generated:** 2026-11-28  

> This diagram is based on the **actual dataset files** after inspection.
> No SQL tables have been created yet. This model must be reviewed and approved before P6 (data cleaning) begins.

---

## Table Summary

| Table | Rows | Columns | Role |
|-------|------|---------|------|
| `customers` | 3,000 | 12 | Dimension — customer profiles |
| `products` | 345 | 10 | Dimension — product catalog |
| `orders` | 14,000 | 20 | Fact — order headers |
| `order_items` | 29,671 | 11 | Fact — individual order lines |
| `returns` | 2,433 | 15 | Fact — return transactions |

---

## Relationship Diagram

```mermaid
erDiagram
    customers {
        string customer_id PK
        string customer_name
        string country
        string region
        string currency_code
        string signup_date
        string acquisition_channel
        string preferred_device
        string newsletter_opt_in
        string first_order_date
        int lifetime_orders
        float lifetime_spend_usd
    }

    products {
        string product_id PK
        string product_name
        string category
        string subcategory
        string brand
        float list_price_usd
        float unit_cost_usd
        float weight_kg
        string launch_date
        string is_active
    }

    orders {
        string order_id PK
        string customer_id FK
        string order_date
        string order_month
        string sales_channel
        string device_type
        string payment_method
        string shipping_country
        string shipping_region
        string currency_code
        float fx_rate_to_usd
        int items_count
        float gross_amount_local
        float discount_local
        float shipping_fee_local
        float tax_local
        float order_total_local
        float order_total_usd
        string order_status
        int delivery_days
    }

    order_items {
        string order_item_id PK
        string order_id FK
        string product_id FK
        int quantity
        float unit_price_local
        float line_discount_local
        float line_total_local
        float line_total_usd
        float unit_cost_usd
        float line_profit_usd
        string currency_code
    }

    returns {
        string return_id PK
        string order_id FK
        string order_item_id FK
        string product_id FK
        string customer_id FK
        string return_date
        string return_month
        int days_to_return
        int quantity_returned
        string return_reason
        string item_condition
        float refund_amount_local
        float refund_amount_usd
        string restocked
        string currency_code
    }

    customers ||--o{ orders : "places"
    customers ||--o{ returns : "initiates"
    products  ||--o{ order_items : "appears in"
    products  ||--o{ returns : "is returned via"
    orders    ||--o{ order_items : "contains"
    orders    ||--o{ returns : "has"
    order_items ||--o{ returns : "is returned as"
```

---

## Relationships — Key Details

| Relationship | Type | Join Columns | Notes |
|---|---|---|---|
| `customers` → `orders` | One-to-Many | `customer_id` | A customer can have many orders |
| `customers` → `returns` | One-to-Many | `customer_id` | A customer can initiate many returns |
| `products` → `order_items` | One-to-Many | `product_id` | A product can appear on many order lines |
| `products` → `returns` | One-to-Many | `product_id` | A product can be returned many times |
| `orders` → `order_items` | One-to-Many | `order_id` | An order contains many line items |
| `orders` → `returns` | One-to-Many | `order_id` | An order can have many return records |
| `order_items` → `returns` | One-to-Many | `order_item_id` | A line item can have at most one return (verified) |

---

## Primary Keys — Verified Unique ✅

| Table | Primary Key | Unique? |
|-------|------------|---------|
| `customers` | `customer_id` | ✅ Yes — 3,000 unique values |
| `products` | `product_id` | ✅ Yes — 345 unique values |
| `orders` | `order_id` | ✅ Yes — 14,000 unique values |
| `order_items` | `order_item_id` | ✅ Yes — 29,671 unique values |
| `returns` | `return_id` | ✅ Yes — 2,433 unique values |

---

## Foreign Keys — Verified ✅

| Child Table | Child Column | Parent Table | Parent Column | Orphans? |
|-------------|-------------|-------------|--------------|---------|
| `orders` | `customer_id` | `customers` | `customer_id` | ✅ None |
| `returns` | `customer_id` | `customers` | `customer_id` | ✅ None |
| `order_items` | `product_id` | `products` | `product_id` | ✅ None |
| `returns` | `product_id` | `products` | `product_id` | ✅ None |
| `order_items` | `order_id` | `orders` | `order_id` | ✅ None |
| `returns` | `order_id` | `orders` | `order_id` | ✅ None |
| `returns` | `order_item_id` | `order_items` | `order_item_id` | ✅ None |

---

## Schema Type

This dataset uses a **header-and-line (snowflake-adjacent) pattern**:

- `orders` is the **order header** table — one row per basket/order
- `order_items` is the **order line** table — one row per product per order
- `returns` links back to both the header (`order_id`) and the specific line (`order_item_id`)

> **Important for analysis:**  
> Do NOT sum `order_total_usd` and `line_total_usd` together — this double counts.  
> Use `order_items` for product-level metrics; use `orders` for basket-level metrics.

---

## Unresolved Issues / Limitations

| # | Issue | Table | Detail |
|---|-------|-------|--------|
| 1 | `first_order_date` has 34 NULLs | `customers` | 1.13% of customers — likely new registrants without any order yet. Harmless. |
| 2 | `delivery_days` has 1,246 NULLs | `orders` | 8.9% — these are likely Cancelled or Pending orders with no delivery. Confirm before using this column. |
| 3 | Date columns stored as strings | All tables | `order_date`, `return_date`, `signup_date`, etc. are stored as text (DD-MM-YYYY). Must be converted to proper date type during P6 cleaning. |
| 4 | `lifetime_orders` and `lifetime_spend_usd` | `customers` | These are summary/rollup fields — they are derived from the orders table. Do not use them in joins or aggregation alongside raw order data to avoid double-counting. |

---

## Recommended Return Rate Formula

Based on actual columns found in the dataset:

$$
\text{Item-level Return Rate} = \frac{\sum \text{returns.quantity\_returned}}{\sum \text{order\_items.quantity}} \times 100
$$

**Current values (unfiltered dataset):**

| Formula | Value |
|---------|-------|
| Item-level return rate | **6.90%** |
| Order-line return rate | 8.20% |
| Order-level return rate | 15.88% |

> The item-level rate (6.90%) is the most accurate and will be used as the primary KPI.

---

## ✅ Approval Gate

> Do NOT proceed to P6 (Data Cleaning) until this model is reviewed and approved.
>
> Key decisions needed:
> 1. Confirm the return rate formula to use (item-level recommended)
> 2. Confirm whether `customers.csv` is in scope for this project
> 3. Confirm how to handle `delivery_days` NULLs (keep or exclude from analysis)

---

*Last updated: 2026-11-28 | Stage: P4/P5 — Dataset Inspection & Data Dictionary*
