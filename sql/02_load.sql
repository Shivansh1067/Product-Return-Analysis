-- =============================================================================
-- 02_load.sql
-- P7 — Oracle Data Loading & Post-Load Verification Script
-- Project: Product Returns and Refund Analysis
-- =============================================================================
-- Prerequisites:
--   1. Run python/data_cleaning.py to generate data/clean/*_clean.csv
--   2. Run sql/01_ddl.sql in your Oracle schema
--   3. Load cleaned CSVs via SQL*Loader (control files in sql/ctl/) OR SQLcl LOAD:
--
--   Option A: SQL*Loader commands (run from project root):
--     sqlldr userid=<user>/<pass>@<service> control=sql/ctl/customers.ctl   log=sql/logs/customers.log
--     sqlldr userid=<user>/<pass>@<service> control=sql/ctl/products.ctl    log=sql/logs/products.log
--     sqlldr userid=<user>/<pass>@<service> control=sql/ctl/orders.ctl      log=sql/logs/orders.log
--     sqlldr userid=<user>/<pass>@<service> control=sql/ctl/order_items.ctl log=sql/logs/order_items.log
--     sqlldr userid=<user>/<pass>@<service> control=sql/ctl/stg_returns.ctl log=sql/logs/stg_returns.log
--
--   Option B: Oracle SQLcl (from project root, after SET LOADFORMAT CSV):
--     SET DATEFORMAT YYYY-MM-DD
--     LOAD customers   data/clean/customers_clean.csv
--     LOAD products    data/clean/products_clean.csv
--     LOAD orders      data/clean/orders_clean.csv
--     LOAD order_items data/clean/order_items_clean.csv
--     LOAD stg_returns data/clean/returns_clean.csv
-- =============================================================================

-- Step 1: Detect and log any orphan return rows (TC-01) from stg_returns
INSERT INTO return_audit_exceptions (return_id, order_id, order_item_id, exception_type, exception_detail)
SELECT
    sr.return_id,
    sr.order_id,
    sr.order_item_id,
    'ORPHAN_RETURN',
    CASE
        WHEN o.order_id IS NULL THEN 'Missing parent order_id in orders'
        WHEN oi.order_item_id IS NULL THEN 'Missing parent order_item_id in order_items'
        WHEN p.product_id IS NULL THEN 'Missing parent product_id in products'
        WHEN c.customer_id IS NULL THEN 'Missing parent customer_id in customers'
    END
FROM stg_returns sr
LEFT JOIN orders o ON sr.order_id = o.order_id
LEFT JOIN order_items oi ON sr.order_item_id = oi.order_item_id
LEFT JOIN products p ON sr.product_id = p.product_id
LEFT JOIN customers c ON sr.customer_id = c.customer_id
WHERE o.order_id IS NULL
   OR oi.order_item_id IS NULL
   OR p.product_id IS NULL
   OR c.customer_id IS NULL;

-- Step 2: Load validated returns into production RETURNS table
INSERT INTO returns (
    return_id, order_id, order_item_id, product_id, customer_id,
    return_date, return_month, days_to_return, quantity_returned,
    return_reason, item_condition, refund_amount_local, refund_amount_usd,
    restocked, currency_code
)
SELECT
    sr.return_id, sr.order_id, sr.order_item_id, sr.product_id, sr.customer_id,
    sr.return_date, sr.return_month, sr.days_to_return, sr.quantity_returned,
    sr.return_reason, sr.item_condition, sr.refund_amount_local, sr.refund_amount_usd,
    sr.restocked, sr.currency_code
FROM stg_returns sr
WHERE EXISTS (SELECT 1 FROM orders o WHERE o.order_id = sr.order_id)
  AND EXISTS (SELECT 1 FROM order_items oi WHERE oi.order_item_id = sr.order_item_id)
  AND EXISTS (SELECT 1 FROM products p WHERE p.product_id = sr.product_id)
  AND EXISTS (SELECT 1 FROM customers c WHERE c.customer_id = sr.customer_id);

COMMIT;

-- =============================================================================
-- Step 3: Post-Load Row Count & Integrity Verification
-- Expected counts: customers=3000, products=345, orders=14000,
--                  order_items=29671, returns=2433, exceptions=0
-- =============================================================================
SELECT 'CUSTOMERS' AS table_name, COUNT(*) AS row_count, 3000 AS expected_count FROM customers
UNION ALL
SELECT 'PRODUCTS', COUNT(*), 345 FROM products
UNION ALL
SELECT 'ORDERS', COUNT(*), 14000 FROM orders
UNION ALL
SELECT 'ORDER_ITEMS', COUNT(*), 29671 FROM order_items
UNION ALL
SELECT 'RETURNS', COUNT(*), 2433 FROM returns
UNION ALL
SELECT 'RETURN_AUDIT_EXCEPTIONS', COUNT(*), 0 FROM return_audit_exceptions;
