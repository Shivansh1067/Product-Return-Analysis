-- =============================================================================
-- 01_ddl.sql
-- P7 — Oracle SQL Schema Definition (DDL)
-- Project: Product Returns and Refund Analysis
-- Dataset: Global E-Commerce Orders & Returns 2024–2026
-- Target RDBMS: Oracle Database 19c / 21c / 23ai
-- =============================================================================

-- Clean up existing objects if re-running (ignore errors on fresh schema)
BEGIN
    FOR t IN (
        SELECT table_name FROM user_tables
        WHERE table_name IN (
            'RETURNS', 'STG_RETURNS', 'ORDER_ITEMS', 'ORDERS',
            'PRODUCTS', 'CUSTOMERS', 'RETURN_AUDIT_EXCEPTIONS'
        )
    ) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

-- =============================================================================
-- 1. DIMENSION: CUSTOMERS (3,000 rows)
-- =============================================================================
CREATE TABLE customers (
    customer_id          VARCHAR2(15)   NOT NULL,
    customer_name        VARCHAR2(120)  NOT NULL,
    country              VARCHAR2(80)   NOT NULL,
    region               VARCHAR2(50)   NOT NULL,
    currency_code        CHAR(3)        NOT NULL,
    signup_date          DATE           NOT NULL,
    acquisition_channel  VARCHAR2(50)   NOT NULL,
    preferred_device     VARCHAR2(20)   NOT NULL,
    newsletter_opt_in    VARCHAR2(3)    NOT NULL,
    first_order_date     DATE           NULL,
    lifetime_orders      NUMBER(10, 0)  NOT NULL,
    lifetime_spend_usd   NUMBER(12, 2)  NOT NULL,
    CONSTRAINT pk_customers PRIMARY KEY (customer_id),
    CONSTRAINT chk_cust_device CHECK (preferred_device IN ('Desktop', 'Mobile')),
    CONSTRAINT chk_cust_optin CHECK (newsletter_opt_in IN ('Yes', 'No')),
    CONSTRAINT chk_cust_orders CHECK (lifetime_orders >= 0),
    CONSTRAINT chk_cust_spend CHECK (lifetime_spend_usd >= 0),
    CONSTRAINT chk_cust_first_order CHECK (first_order_date IS NULL OR first_order_date >= signup_date)
);

COMMENT ON TABLE customers IS 'Dimension table containing customer profiles and pre-aggregated lifetime metrics.';

-- =============================================================================
-- 2. DIMENSION: PRODUCTS (345 rows)
-- =============================================================================
CREATE TABLE products (
    product_id      VARCHAR2(15)   NOT NULL,
    product_name    VARCHAR2(150)  NOT NULL,
    category        VARCHAR2(60)   NOT NULL,
    subcategory     VARCHAR2(60)   NOT NULL,
    brand           VARCHAR2(60)   NOT NULL,
    list_price_usd  NUMBER(10, 2)  NOT NULL,
    unit_cost_usd   NUMBER(10, 2)  NOT NULL,
    weight_kg       NUMBER(8, 2)   NOT NULL,
    launch_date     DATE           NOT NULL,
    is_active       VARCHAR2(3)    NOT NULL,
    CONSTRAINT pk_products PRIMARY KEY (product_id),
    CONSTRAINT chk_prod_price CHECK (list_price_usd > 0),
    CONSTRAINT chk_prod_cost CHECK (unit_cost_usd > 0 AND unit_cost_usd < list_price_usd),
    CONSTRAINT chk_prod_weight CHECK (weight_kg > 0),
    CONSTRAINT chk_prod_active CHECK (is_active IN ('Yes', 'No'))
);

COMMENT ON TABLE products IS 'Dimension table containing the product catalog, hierarchy, and unit costs.';

-- =============================================================================
-- 3. FACT (HEADER): ORDERS (14,000 rows)
-- =============================================================================
CREATE TABLE orders (
    order_id            VARCHAR2(15)   NOT NULL,
    customer_id         VARCHAR2(15)   NOT NULL,
    order_date          DATE           NOT NULL,
    order_month         CHAR(7)        NOT NULL,
    sales_channel       VARCHAR2(40)   NOT NULL,
    device_type         VARCHAR2(20)   NOT NULL,
    payment_method      VARCHAR2(40)   NOT NULL,
    shipping_country    VARCHAR2(80)   NOT NULL,
    shipping_region     VARCHAR2(50)   NOT NULL,
    currency_code       CHAR(3)        NOT NULL,
    fx_rate_to_usd      NUMBER(12, 6)  NOT NULL,
    items_count         NUMBER(10, 0)  NOT NULL,
    gross_amount_local  NUMBER(14, 2)  NOT NULL,
    discount_local      NUMBER(14, 2)  NOT NULL,
    shipping_fee_local  NUMBER(12, 2)  NOT NULL,
    tax_local           NUMBER(12, 2)  NOT NULL,
    order_total_local   NUMBER(14, 2)  NOT NULL,
    order_total_usd     NUMBER(14, 2)  NOT NULL,
    order_status        VARCHAR2(20)   NOT NULL,
    delivery_days       NUMBER(5, 0)   NULL,
    CONSTRAINT pk_orders PRIMARY KEY (order_id),
    CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    CONSTRAINT chk_ord_fx CHECK (fx_rate_to_usd > 0),
    CONSTRAINT chk_ord_items CHECK (items_count >= 1),
    CONSTRAINT chk_ord_gross CHECK (gross_amount_local > 0),
    CONSTRAINT chk_ord_disc CHECK (discount_local >= 0),
    CONSTRAINT chk_ord_ship CHECK (shipping_fee_local >= 0),
    CONSTRAINT chk_ord_tax CHECK (tax_local >= 0),
    CONSTRAINT chk_ord_total CHECK (order_total_local > 0 AND order_total_usd > 0),
    CONSTRAINT chk_ord_status CHECK (order_status IN ('Delivered', 'Cancelled', 'Shipped', 'Processing')),
    CONSTRAINT chk_ord_deliv CHECK (delivery_days IS NULL OR delivery_days >= 0)
);

CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_orders_month_status ON orders (order_month, order_status);

COMMENT ON TABLE orders IS 'Fact header table at order_id grain; do not sum with order_items totals.';

-- =============================================================================
-- 4. FACT (LINE): ORDER_ITEMS (29,671 rows)
-- =============================================================================
CREATE TABLE order_items (
    order_item_id        VARCHAR2(15)   NOT NULL,
    order_id             VARCHAR2(15)   NOT NULL,
    product_id           VARCHAR2(15)   NOT NULL,
    quantity             NUMBER(10, 0)  NOT NULL,
    unit_price_local     NUMBER(12, 2)  NOT NULL,
    line_discount_local  NUMBER(12, 2)  NOT NULL,
    line_total_local     NUMBER(14, 2)  NOT NULL,
    line_total_usd       NUMBER(14, 2)  NOT NULL,
    unit_cost_usd        NUMBER(10, 2)  NOT NULL,
    line_profit_usd      NUMBER(14, 2)  NOT NULL,
    currency_code        CHAR(3)        NOT NULL,
    CONSTRAINT pk_order_items PRIMARY KEY (order_item_id),
    CONSTRAINT fk_oi_order FOREIGN KEY (order_id) REFERENCES orders (order_id),
    CONSTRAINT fk_oi_product FOREIGN KEY (product_id) REFERENCES products (product_id),
    CONSTRAINT chk_oi_qty CHECK (quantity >= 1),
    CONSTRAINT chk_oi_price CHECK (unit_price_local > 0),
    CONSTRAINT chk_oi_disc CHECK (line_discount_local >= 0),
    CONSTRAINT chk_oi_total CHECK (line_total_local > 0 AND line_total_usd > 0),
    CONSTRAINT chk_oi_cost CHECK (unit_cost_usd > 0)
);

CREATE INDEX idx_oi_order ON order_items (order_id);
CREATE INDEX idx_oi_product ON order_items (product_id);

COMMENT ON TABLE order_items IS 'Fact line table at order_item_id grain; denominator for product/category return rates.';

-- =============================================================================
-- 5. FACT: RETURNS (2,433 rows) & STAGING TABLE FOR ORPHAN DETECTION (TC-01)
-- =============================================================================
CREATE TABLE returns (
    return_id            VARCHAR2(15)   NOT NULL,
    order_id             VARCHAR2(15)   NOT NULL,
    order_item_id        VARCHAR2(15)   NOT NULL,
    product_id           VARCHAR2(15)   NOT NULL,
    customer_id          VARCHAR2(15)   NOT NULL,
    return_date          DATE           NOT NULL,
    return_month         CHAR(7)        NOT NULL,
    days_to_return       NUMBER(6, 0)   NOT NULL,
    quantity_returned    NUMBER(10, 0)  NOT NULL,
    return_reason        VARCHAR2(60)   NOT NULL,
    item_condition       VARCHAR2(30)   NOT NULL,
    refund_amount_local  NUMBER(14, 2)  NOT NULL,
    refund_amount_usd    NUMBER(14, 2)  NOT NULL,
    restocked            VARCHAR2(3)    NOT NULL,
    currency_code        CHAR(3)        NOT NULL,
    CONSTRAINT pk_returns PRIMARY KEY (return_id),
    CONSTRAINT fk_ret_order FOREIGN KEY (order_id) REFERENCES orders (order_id),
    CONSTRAINT fk_ret_item FOREIGN KEY (order_item_id) REFERENCES order_items (order_item_id),
    CONSTRAINT fk_ret_product FOREIGN KEY (product_id) REFERENCES products (product_id),
    CONSTRAINT fk_ret_customer FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
    CONSTRAINT chk_ret_days CHECK (days_to_return >= 0),
    CONSTRAINT chk_ret_qty CHECK (quantity_returned >= 1),
    CONSTRAINT chk_ret_refund CHECK (refund_amount_local >= 0 AND refund_amount_usd >= 0),
    CONSTRAINT chk_ret_restocked CHECK (restocked IN ('Yes', 'No'))
);

CREATE INDEX idx_ret_order ON returns (order_id);
CREATE INDEX idx_ret_item ON returns (order_item_id);
CREATE INDEX idx_ret_product ON returns (product_id);
CREATE INDEX idx_ret_customer ON returns (customer_id);
CREATE INDEX idx_ret_reason ON returns (return_reason);

COMMENT ON TABLE returns IS 'Fact table of validated return transactions; supports partial and multiple returns per order.';

-- Staging table without FK constraints so orphan return rows (TC-01) can be
-- staged, inspected, and reported rather than rejected silently.
CREATE TABLE stg_returns (
    return_id            VARCHAR2(15),
    order_id             VARCHAR2(15),
    order_item_id        VARCHAR2(15),
    product_id           VARCHAR2(15),
    customer_id          VARCHAR2(15),
    return_date          DATE,
    return_month         CHAR(7),
    days_to_return       NUMBER(6, 0),
    quantity_returned    NUMBER(10, 0),
    return_reason        VARCHAR2(60),
    item_condition       VARCHAR2(30),
    refund_amount_local  NUMBER(14, 2),
    refund_amount_usd    NUMBER(14, 2),
    restocked            VARCHAR2(3),
    currency_code        CHAR(3)
);

CREATE TABLE return_audit_exceptions (
    exception_id         NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    return_id            VARCHAR2(15),
    order_id             VARCHAR2(15),
    order_item_id        VARCHAR2(15),
    exception_type       VARCHAR2(50) NOT NULL,
    exception_detail     VARCHAR2(255),
    detected_at          DATE DEFAULT SYSDATE NOT NULL
);
