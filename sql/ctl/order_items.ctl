OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/clean/order_items_clean.csv'
BADFILE 'sql/logs/order_items.bad'
DISCARDFILE 'sql/logs/order_items.dsc'
TRUNCATE
INTO TABLE order_items
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price_local,
    line_discount_local,
    line_total_local,
    line_total_usd,
    unit_cost_usd,
    line_profit_usd,
    currency_code
)
