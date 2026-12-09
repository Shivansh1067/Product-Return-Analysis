OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/clean/products_clean.csv'
BADFILE 'sql/logs/products.bad'
DISCARDFILE 'sql/logs/products.dsc'
TRUNCATE
INTO TABLE products
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    product_id,
    product_name,
    category,
    subcategory,
    brand,
    list_price_usd,
    unit_cost_usd,
    weight_kg,
    launch_date DATE "YYYY-MM-DD",
    is_active
)
