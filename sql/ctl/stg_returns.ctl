OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/clean/returns_clean.csv'
BADFILE 'sql/logs/stg_returns.bad'
DISCARDFILE 'sql/logs/stg_returns.dsc'
TRUNCATE
INTO TABLE stg_returns
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    return_id,
    order_id,
    order_item_id,
    product_id,
    customer_id,
    return_date DATE "YYYY-MM-DD",
    return_month,
    days_to_return,
    quantity_returned,
    return_reason,
    item_condition,
    refund_amount_local,
    refund_amount_usd,
    restocked,
    currency_code
)
