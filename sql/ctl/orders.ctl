OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/clean/orders_clean.csv'
BADFILE 'sql/logs/orders.bad'
DISCARDFILE 'sql/logs/orders.dsc'
TRUNCATE
INTO TABLE orders
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    order_id,
    customer_id,
    order_date DATE "YYYY-MM-DD",
    order_month,
    sales_channel,
    device_type,
    payment_method,
    shipping_country,
    shipping_region,
    currency_code,
    fx_rate_to_usd,
    items_count,
    gross_amount_local,
    discount_local,
    shipping_fee_local,
    tax_local,
    order_total_local,
    order_total_usd,
    order_status,
    delivery_days
)
