# Data Quality Report

**Project:** Product Returns and Refund Analysis  
**Dataset:** Global E-Commerce Orders & Returns 2024–2026 (Prime Levels — Synthetic)  
**Source URL:** https://prime-levels.com/data-hub/global-ecommerce-orders-returns-2024-2026  
**Raw Data Integrity:** All 5 original CSVs in `data/raw/` remain strictly unmodified. Cleaned outputs are stored in `data/clean/`.

---

## 1. Dataset Inventory & Completeness

| Table | Raw Rows | Clean Rows | Columns | Duplicate Rows | PK Unique? | Missing Value Summary |
|---|---:|---:|---:|---:|---|---|
| `customers` | 3,000 | 3,000 | 12 | 0 | Yes (`customer_id`) | `first_order_date`: 34 NULLs (1.13%) — all verified `lifetime_orders = 0` |
| `products` | 345 | 345 | 10 | 0 | Yes (`product_id`) | 0 missing values |
| `orders` | 14,000 | 14,000 | 20 | 0 | Yes (`order_id`) | `delivery_days`: 1,246 NULLs (8.90%) — 807 Cancelled + 439 Processing |
| `order_items` | 29,671 | 29,671 | 11 | 0 | Yes (`order_item_id`) | 0 missing values |
| `returns` | 2,433 | 2,433 | 15 | 0 | Yes (`return_id`) | 0 missing values |
| **Total** | **49,449** | **49,449** | **68** | **0** | **100% Unique** | **1,280 structural NULLs (all explained)** |

---

## 2. Foreign Key & Referential Integrity Checks

All 7 foreign-key relationships were verified in Python (`inspect_dataset.py`, `data_cleaning.py`) and Oracle SQL verification logic (`test_return_analysis.py`):

| Child Table.Column | Parent Table.Column | Unmatched / Orphan Rows | Status |
|---|---|---:|---|
| `orders.customer_id` | `customers.customer_id` | 0 | PASS |
| `returns.customer_id` | `customers.customer_id` | 0 | PASS |
| `order_items.product_id` | `products.product_id` | 0 | PASS |
| `returns.product_id` | `products.product_id` | 0 | PASS |
| `order_items.order_id` | `orders.order_id` | 0 | PASS |
| `returns.order_id` | `orders.order_id` | 0 | PASS |
| `returns.order_item_id` | `order_items.order_item_id` | 0 | PASS |

---

## 3. Cleaning Rules & Domain Validation Checks

1. **Date Format Standardization:** All 5 date columns (`signup_date`, `first_order_date`, `launch_date`, `order_date`, `return_date`) were stored as `DD-MM-YYYY` text in raw CSVs. All non-null dates parsed with **0 failures** and were converted to ISO `YYYY-MM-DD` in `data/clean/*_clean.csv` for direct Oracle `TO_DATE(..., 'YYYY-MM-DD')` loading.
2. **Chronological Consistency:**
   - Orders placed before `customers.signup_date`: **0**
   - Returns initiated before `orders.order_date`: **0**
   - Mismatches between `days_to_return` and `(return_date - order_date)`: **0** (range: 2 to 30 days; mean: 15.94 days; median: 16.0 days).
3. **Order Status Eligibility:** All **2,433** return rows belong exclusively to orders with `order_status = 'Delivered'` (`12,030` Delivered orders; `0` returns for Cancelled/Shipped/Processing orders).
4. **Arithmetic Integrity:**
   - `order_items.line_total_local = quantity * unit_price_local - line_discount_local`: **0 mismatches** (>0.02 tolerance).
   - `orders.order_total_local = gross_amount_local - discount_local + shipping_fee_local + tax_local`: **0 mismatches** (>0.02 tolerance).
5. **Quantity & Refund Bounds:**
   - Returns with `quantity_returned < 1`: **0**
   - Returns with `quantity_returned > order_items.quantity`: **0**
   - Returns with `refund_amount_local > line_total_local` (>0.02 tolerance): **0**

---

## 4. Key Findings & Treatment Decisions

| Finding | Count | Severity | Treatment Decision |
|---|---:|---|---|
| `customers.first_order_date` NULLs | 34 | Low (Structural) | Retained as `NULL`; all 34 correspond to customers with `lifetime_orders = 0`. |
| `orders.delivery_days` NULLs | 1,246 | Low (Structural) | Retained as `NULL`; 807 are `Cancelled` and 439 are `Processing` orders not yet delivered. |
| Partial line returns (`quantity_returned < quantity`) | 368 | Informational | Preserved all rows; computed `net_units_retained = quantity - quantity_returned` in merged table and SQL views. |
| Multi-return orders & repeat-return customers | 203 orders / 583 customers | Informational | Preserved all line-level events; aggregated `returns` at `order_item_id` grain before joining to prevent denominator inflation. |
| **Damaged items marked `restocked = 'Yes'`** | **366 returns (445 units, $65,968.07)** | **Medium (Operational Anomaly)** | **Flagged** in `data/clean/data_quality_flags.csv` and Oracle view `vw_damaged_restocked_audit` for warehouse QA review; retained in clean data to preserve financial totals. |
