-- =============================================================================
-- 04_views.sql
-- P7 — Reusable Oracle Analytical Views for Reporting & Power BI
-- Project: Product Returns and Refund Analysis
-- =============================================================================

-- -----------------------------------------------------------------------------
-- View 1: Executive KPI Overview (Item-level, Delivered-only, Line, Order rates)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_kpi_overview AS
WITH ord_stats AS (
    SELECT
        COUNT(*) AS total_orders,
        SUM(CASE WHEN order_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_orders
    FROM orders
),
item_stats AS (
    SELECT
        COUNT(*) AS total_order_lines,
        SUM(oi.quantity) AS total_units_ordered,
        SUM(CASE WHEN o.order_status = 'Delivered' THEN oi.quantity ELSE 0 END) AS delivered_units_ordered,
        ROUND(SUM(oi.line_total_usd), 2) AS total_line_revenue_usd
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
),
ret_stats AS (
    SELECT
        COUNT(*) AS total_return_events,
        COUNT(DISTINCT order_id) AS orders_with_return,
        SUM(quantity_returned) AS total_units_returned,
        ROUND(SUM(refund_amount_usd), 2) AS total_refund_usd,
        ROUND(AVG(days_to_return), 2) AS avg_days_to_return
    FROM returns
)
SELECT
    os.total_orders,
    os.delivered_orders,
    rs.orders_with_return,
    its.total_order_lines,
    rs.total_return_events,
    its.total_units_ordered,
    its.delivered_units_ordered,
    rs.total_units_returned,
    (its.total_units_ordered - rs.total_units_returned) AS net_units_retained,
    ROUND(rs.total_units_returned / NULLIF(its.total_units_ordered, 0) * 100, 2) AS item_return_rate_pct,
    ROUND(rs.total_units_returned / NULLIF(its.delivered_units_ordered, 0) * 100, 2) AS delivered_item_return_rate_pct,
    ROUND(rs.total_return_events / NULLIF(its.total_order_lines, 0) * 100, 2) AS line_return_rate_pct,
    ROUND(rs.orders_with_return / NULLIF(os.total_orders, 0) * 100, 2) AS order_return_rate_pct,
    its.total_line_revenue_usd,
    rs.total_refund_usd,
    ROUND(rs.total_refund_usd / NULLIF(its.total_line_revenue_usd, 0) * 100, 2) AS refund_to_revenue_pct,
    rs.avg_days_to_return
FROM ord_stats os
CROSS JOIN item_stats its
CROSS JOIN ret_stats rs;

-- -----------------------------------------------------------------------------
-- View 2: Product Return Rates (Aggregated at order_item_id first to prevent fan-out)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_product_return_rates AS
WITH ret_by_item AS (
    SELECT
        order_item_id,
        COUNT(*) AS return_events,
        SUM(quantity_returned) AS qty_returned,
        SUM(refund_amount_usd) AS refund_usd
    FROM returns
    GROUP BY order_item_id
)
SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.subcategory,
    p.brand,
    COUNT(oi.order_item_id) AS order_lines,
    SUM(oi.quantity) AS units_ordered,
    COALESCE(SUM(r.qty_returned), 0) AS units_returned,
    COALESCE(SUM(r.return_events), 0) AS return_events,
    ROUND(SUM(oi.line_total_usd), 2) AS gross_revenue_usd,
    ROUND(COALESCE(SUM(r.refund_usd), 0), 2) AS refund_usd,
    ROUND(COALESCE(SUM(r.qty_returned), 0) / NULLIF(SUM(oi.quantity), 0) * 100, 2) AS return_rate_pct,
    DENSE_RANK() OVER (
        ORDER BY ROUND(COALESCE(SUM(r.qty_returned), 0) / NULLIF(SUM(oi.quantity), 0) * 100, 2) DESC,
                 COALESCE(SUM(r.qty_returned), 0) DESC
    ) AS return_rate_rank
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN ret_by_item r ON oi.order_item_id = r.order_item_id
GROUP BY p.product_id, p.product_name, p.category, p.subcategory, p.brand;

-- -----------------------------------------------------------------------------
-- View 3: Category Return Rates
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_category_return_rates AS
WITH ret_by_item AS (
    SELECT
        order_item_id,
        COUNT(*) AS return_events,
        SUM(quantity_returned) AS qty_returned,
        SUM(refund_amount_usd) AS refund_usd
    FROM returns
    GROUP BY order_item_id
)
SELECT
    p.category,
    COUNT(DISTINCT p.product_id) AS products_count,
    COUNT(oi.order_item_id) AS order_lines,
    SUM(oi.quantity) AS units_ordered,
    COALESCE(SUM(r.qty_returned), 0) AS units_returned,
    COALESCE(SUM(r.return_events), 0) AS return_events,
    ROUND(SUM(oi.line_total_usd), 2) AS gross_revenue_usd,
    ROUND(COALESCE(SUM(r.refund_usd), 0), 2) AS refund_usd,
    ROUND(COALESCE(SUM(r.qty_returned), 0) / NULLIF(SUM(oi.quantity), 0) * 100, 2) AS return_rate_pct,
    ROUND(COALESCE(SUM(r.refund_usd), 0) / NULLIF(SUM(oi.line_total_usd), 0) * 100, 2) AS refund_rate_pct
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN ret_by_item r ON oi.order_item_id = r.order_item_id
GROUP BY p.category;

-- -----------------------------------------------------------------------------
-- View 4: Top 5 Return Reasons
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_top5_return_reasons AS
SELECT
    reason_rank,
    return_reason,
    return_events,
    units_returned,
    refund_usd,
    event_share_pct,
    unit_share_pct
FROM (
    SELECT
        DENSE_RANK() OVER (ORDER BY COUNT(*) DESC, SUM(quantity_returned) DESC) AS reason_rank,
        return_reason,
        COUNT(*) AS return_events,
        SUM(quantity_returned) AS units_returned,
        ROUND(SUM(refund_amount_usd), 2) AS refund_usd,
        ROUND(COUNT(*) / SUM(COUNT(*)) OVER () * 100, 2) AS event_share_pct,
        ROUND(SUM(quantity_returned) / SUM(SUM(quantity_returned)) OVER () * 100, 2) AS unit_share_pct
    FROM returns
    GROUP BY return_reason
)
WHERE reason_rank <= 5;

-- -----------------------------------------------------------------------------
-- View 5: Monthly Order-Cohort Return Trends
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_monthly_return_trends AS
WITH ret_by_item AS (
    SELECT
        order_item_id,
        SUM(quantity_returned) AS qty_returned,
        SUM(refund_amount_usd) AS refund_usd
    FROM returns
    GROUP BY order_item_id
)
SELECT
    o.order_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.quantity) AS units_ordered,
    COALESCE(SUM(r.qty_returned), 0) AS units_returned_cohort,
    ROUND(SUM(oi.line_total_usd), 2) AS gross_revenue_usd,
    ROUND(COALESCE(SUM(r.refund_usd), 0), 2) AS refund_usd_cohort,
    ROUND(COALESCE(SUM(r.qty_returned), 0) / NULLIF(SUM(oi.quantity), 0) * 100, 2) AS cohort_return_rate_pct
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
LEFT JOIN ret_by_item r ON oi.order_item_id = r.order_item_id
GROUP BY o.order_month;

-- -----------------------------------------------------------------------------
-- View 6: Orphan Returns Detection View (TC-01 on Staged Returns)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_orphan_returns AS
SELECT
    sr.return_id,
    sr.order_id,
    sr.order_item_id,
    sr.product_id,
    sr.customer_id,
    sr.return_date,
    sr.quantity_returned,
    CASE WHEN o.order_id IS NULL THEN 'MISSING_ORDER' ELSE 'OK' END AS order_fk_status,
    CASE WHEN oi.order_item_id IS NULL THEN 'MISSING_ORDER_ITEM' ELSE 'OK' END AS item_fk_status,
    CASE WHEN p.product_id IS NULL THEN 'MISSING_PRODUCT' ELSE 'OK' END AS product_fk_status,
    CASE WHEN c.customer_id IS NULL THEN 'MISSING_CUSTOMER' ELSE 'OK' END AS customer_fk_status
FROM stg_returns sr
LEFT JOIN orders o ON sr.order_id = o.order_id
LEFT JOIN order_items oi ON sr.order_item_id = oi.order_item_id
LEFT JOIN products p ON sr.product_id = p.product_id
LEFT JOIN customers c ON sr.customer_id = c.customer_id
WHERE o.order_id IS NULL
   OR oi.order_item_id IS NULL
   OR p.product_id IS NULL
   OR c.customer_id IS NULL;

-- -----------------------------------------------------------------------------
-- View 7: Partial & Repeated Return Verification View (TC-02 & TC-03)
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_partial_and_repeated_returns AS
SELECT
    oi.order_item_id,
    oi.order_id,
    oi.product_id,
    oi.quantity AS quantity_ordered,
    COUNT(r.return_id) AS return_event_count,
    COALESCE(SUM(r.quantity_returned), 0) AS cumulative_qty_returned,
    (oi.quantity - COALESCE(SUM(r.quantity_returned), 0)) AS net_units_retained,
    CASE
        WHEN COALESCE(SUM(r.quantity_returned), 0) = 0 THEN 'NO_RETURN'
        WHEN COALESCE(SUM(r.quantity_returned), 0) < oi.quantity THEN 'PARTIAL_RETURN'
        WHEN COALESCE(SUM(r.quantity_returned), 0) = oi.quantity THEN 'FULL_RETURN'
        ELSE 'OVER_RETURN_ANOMALY'
    END AS return_completeness_flag,
    CASE
        WHEN COUNT(r.return_id) > 1 THEN 'REPEATED_ITEM_RETURN'
        WHEN COUNT(r.return_id) = 1 THEN 'SINGLE_RETURN_EVENT'
        ELSE 'NONE'
    END AS repeat_event_flag
FROM order_items oi
JOIN returns r ON oi.order_item_id = r.order_item_id
GROUP BY oi.order_item_id, oi.order_id, oi.product_id, oi.quantity;

-- -----------------------------------------------------------------------------
-- View 8: Warehouse QA Anomaly — Damaged Items Marked Restocked
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_damaged_restocked_audit AS
SELECT
    r.return_id,
    r.order_id,
    r.order_item_id,
    r.product_id,
    p.product_name,
    p.category,
    r.return_date,
    r.return_reason,
    r.item_condition,
    r.restocked,
    r.quantity_returned,
    r.refund_amount_usd
FROM returns r
JOIN products p ON r.product_id = p.product_id
WHERE r.item_condition = 'Damaged'
  AND r.restocked = 'Yes';
