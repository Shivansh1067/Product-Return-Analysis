-- =============================================================================
-- 03_analysis_queries.sql
-- P7 / P8 — Oracle SQL Analytical & Validation Queries
-- Project: Product Returns and Refund Analysis
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Q1: Executive KPI Summary (All Orders vs. Delivered Orders)
-- Verified Benchmarks:
--   Item-level Return Rate (All):       6.90% (2,882 / 41,784)
--   Item-level Return Rate (Delivered): 8.01% (2,882 / 35,994)
--   Line-level Return Rate:             8.20% (2,433 / 29,671)
--   Order-level Return Rate:           15.88% (2,223 / 14,000)
--   Total Refund USD:              $410,427.05
-- -----------------------------------------------------------------------------
SELECT * FROM vw_kpi_overview;

-- -----------------------------------------------------------------------------
-- Q2: Category-Level Return Rate & Refund Impact
-- -----------------------------------------------------------------------------
SELECT
    category,
    products_count,
    order_lines,
    units_ordered,
    units_returned,
    return_events,
    gross_revenue_usd,
    refund_usd,
    return_rate_pct,
    refund_rate_pct
FROM vw_category_return_rates
ORDER BY return_rate_pct DESC;

-- -----------------------------------------------------------------------------
-- Q3: Subcategory-Level Return Rate Drill-Down
-- -----------------------------------------------------------------------------
WITH ret_by_item AS (
    SELECT order_item_id, SUM(quantity_returned) AS qty_returned, SUM(refund_amount_usd) AS refund_usd
    FROM returns
    GROUP BY order_item_id
)
SELECT
    p.category,
    p.subcategory,
    SUM(oi.quantity) AS units_ordered,
    COALESCE(SUM(r.qty_returned), 0) AS units_returned,
    ROUND(SUM(oi.line_total_usd), 2) AS gross_revenue_usd,
    ROUND(COALESCE(SUM(r.refund_usd), 0), 2) AS refund_usd,
    ROUND(COALESCE(SUM(r.qty_returned), 0) / NULLIF(SUM(oi.quantity), 0) * 100, 2) AS return_rate_pct
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN ret_by_item r ON oi.order_item_id = r.order_item_id
GROUP BY p.category, p.subcategory
ORDER BY return_rate_pct DESC;

-- -----------------------------------------------------------------------------
-- Q4: Top 15 Products by Return Rate (Minimum 50 Units Ordered)
-- -----------------------------------------------------------------------------
SELECT
    product_id,
    product_name,
    category,
    subcategory,
    brand,
    units_ordered,
    units_returned,
    return_rate_pct,
    gross_revenue_usd,
    refund_usd,
    return_rate_rank
FROM vw_product_return_rates
WHERE units_ordered >= 50
ORDER BY return_rate_pct DESC, units_returned DESC
FETCH FIRST 15 ROWS ONLY;

-- -----------------------------------------------------------------------------
-- Q5: Top 5 Return Reasons (Ranked by Return Events & Units Returned)
-- -----------------------------------------------------------------------------
SELECT
    reason_rank,
    return_reason,
    return_events,
    units_returned,
    refund_usd,
    event_share_pct,
    unit_share_pct
FROM vw_top5_return_reasons
ORDER BY reason_rank;

-- -----------------------------------------------------------------------------
-- Q6: TC-01 — Orphan Return Detection (Returns Without Valid Parent Order/Item)
-- Expected on cleaned dataset: 0 rows
-- -----------------------------------------------------------------------------
SELECT * FROM vw_orphan_returns;

-- -----------------------------------------------------------------------------
-- Q7: TC-02 & TC-03 — Partial Returns & Repeated Returns Verification
-- -----------------------------------------------------------------------------
-- 7a. Partial line returns count and sample (Expected: 368 partial line returns)
SELECT
    return_completeness_flag,
    COUNT(*) AS line_count,
    SUM(quantity_ordered) AS total_units_ordered,
    SUM(cumulative_qty_returned) AS total_units_returned,
    SUM(net_units_retained) AS total_units_retained
FROM vw_partial_and_repeated_returns
GROUP BY return_completeness_flag
ORDER BY line_count DESC;

-- 7b. Orders with >1 return record (multi-item returns; Expected: 203 orders)
SELECT
    order_id,
    COUNT(*) AS return_records_in_order,
    SUM(quantity_returned) AS total_units_returned,
    ROUND(SUM(refund_amount_usd), 2) AS total_refund_usd
FROM returns
GROUP BY order_id
HAVING COUNT(*) > 1
ORDER BY return_records_in_order DESC, total_refund_usd DESC;

-- 7c. Repeat-returner customers (>1 return record; Expected: 583 customers)
SELECT
    c.customer_id,
    c.customer_name,
    c.country,
    COUNT(r.return_id) AS total_return_events,
    SUM(r.quantity_returned) AS total_units_returned,
    ROUND(SUM(r.refund_amount_usd), 2) AS total_refund_usd
FROM customers c
JOIN returns r ON c.customer_id = r.customer_id
GROUP BY c.customer_id, c.customer_name, c.country
HAVING COUNT(r.return_id) > 1
ORDER BY total_return_events DESC, total_refund_usd DESC;

-- -----------------------------------------------------------------------------
-- Q8: Five-Product Manual Verification Query (Acceptance Criterion Check)
-- Selected Products: PRD-0062, PRD-0028, PRD-0263, PRD-0224, PRD-0120
-- -----------------------------------------------------------------------------
SELECT
    product_id,
    product_name,
    category,
    subcategory,
    order_lines,
    units_ordered,
    units_returned,
    return_rate_pct,
    gross_revenue_usd,
    refund_usd
FROM vw_product_return_rates
WHERE product_id IN ('PRD-0062', 'PRD-0028', 'PRD-0263', 'PRD-0224', 'PRD-0120')
ORDER BY return_rate_pct DESC;

-- -----------------------------------------------------------------------------
-- Q9: Monthly Order-Cohort Return Trend (2024-01 to 2026-06)
-- -----------------------------------------------------------------------------
SELECT
    order_month,
    total_orders,
    units_ordered,
    units_returned_cohort,
    cohort_return_rate_pct,
    gross_revenue_usd,
    refund_usd_cohort
FROM vw_monthly_return_trends
ORDER BY order_month;

-- -----------------------------------------------------------------------------
-- Q10: Regional & Sales Channel Return Rate Comparison
-- -----------------------------------------------------------------------------
WITH ret_by_item AS (
    SELECT order_item_id, SUM(quantity_returned) AS qty_returned, SUM(refund_amount_usd) AS refund_usd
    FROM returns
    GROUP BY order_item_id
)
SELECT
    o.shipping_region,
    o.sales_channel,
    COUNT(DISTINCT o.order_id) AS orders_count,
    SUM(oi.quantity) AS units_ordered,
    COALESCE(SUM(r.qty_returned), 0) AS units_returned,
    ROUND(COALESCE(SUM(r.qty_returned), 0) / NULLIF(SUM(oi.quantity), 0) * 100, 2) AS return_rate_pct
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
LEFT JOIN ret_by_item r ON oi.order_item_id = r.order_item_id
GROUP BY o.shipping_region, o.sales_channel
ORDER BY o.shipping_region, return_rate_pct DESC;

-- -----------------------------------------------------------------------------
-- Q11: Item Condition vs. Restocked Operational Audit (366 Damaged+Restocked)
-- -----------------------------------------------------------------------------
SELECT
    item_condition,
    restocked,
    COUNT(*) AS return_events,
    SUM(quantity_returned) AS units_returned,
    ROUND(SUM(refund_amount_usd), 2) AS refund_usd
FROM returns
GROUP BY item_condition, restocked
ORDER BY item_condition, restocked;
