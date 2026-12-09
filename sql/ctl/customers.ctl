OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/clean/customers_clean.csv'
BADFILE 'sql/logs/customers.bad'
DISCARDFILE 'sql/logs/customers.dsc'
TRUNCATE
INTO TABLE customers
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    customer_id,
    customer_name,
    country,
    region,
    currency_code,
    signup_date DATE "YYYY-MM-DD",
    acquisition_channel,
    preferred_device,
    newsletter_opt_in,
    first_order_date DATE "YYYY-MM-DD",
    lifetime_orders,
    lifetime_spend_usd
)
