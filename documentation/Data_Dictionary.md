# Data Dictionary

**Project:** Product Returns and Refund Analysis  
**Dataset:** Global E-Commerce Orders & Returns 2024–2026  
**Publisher:** Prime Levels (prime-levels.com)  
**Type:** Synthetic  
**Generated:** 2026-12-09  

---

## Table: `customers`

- **Rows:** 3,000  
- **Columns:** 12  

| Column | Data Type | PK / FK | Description | Example Value | Required | Validation Rule |
|--------|-----------|---------|-------------|---------------|----------|-----------------|
| `customer_id` | str | Primary Key | Unique identifier for each customer | CST-00001 | Required | Must be unique; format CST-XXXXX |
| `customer_name` | str |  | Full name of the customer | Kofi Garcia | Required | Non-empty text |
| `country` | str |  | Country where the customer is located | Saudi Arabia | Required | Non-empty text; standard country name |
| `region` | str |  | Geographic sales region (e.g. Europe, Asia-Pacific) | Middle East | Required | Non-empty text |
| `currency_code` | str |  | ISO 4217 currency code for the customer's country (e.g. USD, EUR, INR) | SAR | Required | 3-letter ISO code |
| `signup_date` | str |  | Date the customer registered on the platform | 08-11-2023 | Required | Valid date; must be before first_order_date |
| `acquisition_channel` | str |  | Marketing channel through which the customer was acquired (e.g. Organic Search, Paid Search, Direct) | Organic Search | Required | Non-empty categorical value |
| `preferred_device` | str |  | Device type most used by the customer (Desktop or Mobile) | Desktop | Required | One of: Desktop, Mobile |
| `newsletter_opt_in` | str |  | Whether the customer has opted in to newsletters (Yes or No) | Yes | Required | One of: Yes, No |
| `first_order_date` | str |  | Date of the customer's first order; NULL if no orders have been placed yet | 01-07-2024 | Optional | Valid date or NULL; must be on or after signup_date |
| `lifetime_orders` | int64 |  | Total number of non-cancelled orders placed by the customer | 7 | Required | Integer >= 0 |
| `lifetime_spend_usd` | float64 |  | Total amount spent by the customer across all non-cancelled orders, in USD | 3584.4 | Required | Decimal >= 0 |

---

## Table: `products`

- **Rows:** 345  
- **Columns:** 10  

| Column | Data Type | PK / FK | Description | Example Value | Required | Validation Rule |
|--------|-----------|---------|-------------|---------------|----------|-----------------|
| `product_id` | str | Primary Key | Unique identifier for each product | PRD-0001 | Required | Must be unique; format PRD-XXXX |
| `product_name` | str |  | Full name of the product including brand and ID suffix | Northline Footwear 0001 | Required | Non-empty text |
| `category` | str |  | Top-level product category (e.g. Apparel, Electronics) | Apparel | Required | Non-empty categorical value |
| `subcategory` | str |  | Sub-category within the main category (e.g. Footwear, T-Shirts) | Footwear | Required | Non-empty categorical value |
| `brand` | str |  | Brand name of the product | Northline | Required | Non-empty text |
| `list_price_usd` | float64 |  | Recommended retail price of the product in USD | 105.82 | Required | Decimal > 0 |
| `unit_cost_usd` | float64 |  | Cost to the business per unit of the product in USD | 51.08 | Required | Decimal > 0; must be less than list_price_usd |
| `weight_kg` | float64 |  | Weight of the product in kilograms, used for shipping calculations | 4.97 | Required | Decimal > 0 |
| `launch_date` | str |  | Date when the product was launched or made available for sale | 26-06-2023 | Required | Valid date |
| `is_active` | str |  | Whether the product is currently available for sale (Yes or No) | Yes | Required | One of: Yes, No |

---

## Table: `orders`

- **Rows:** 14,000  
- **Columns:** 20  

| Column | Data Type | PK / FK | Description | Example Value | Required | Validation Rule |
|--------|-----------|---------|-------------|---------------|----------|-----------------|
| `order_id` | str | Primary Key | Unique identifier for each customer order | ORD-008373 | Required | Must be unique; format ORD-XXXXXX |
| `customer_id` | str | Foreign Key → customers.customer_id | ID of the customer who placed the order | CST-01476 | Required | Must exist in customers.customer_id |
| `order_date` | str |  | Date the order was placed | 01-01-2024 | Required | Valid date; must be on or after customer signup_date |
| `order_month` | str |  | Year-month label of the order date (e.g. 2024-01), used for time-series analysis | 2024-01 | Required | Format YYYY-MM; derived from order_date |
| `sales_channel` | str |  | Sales channel through which the order was placed (e.g. Website, Mobile App) | Mobile App | Required | Non-empty categorical value |
| `device_type` | str |  | Device used to place the order (Desktop or Mobile) | Mobile | Required | One of: Desktop, Mobile |
| `payment_method` | str |  | Payment method used for the order (e.g. Credit Card, PayPal) | Credit Card | Required | Non-empty categorical value |
| `shipping_country` | str |  | Country to which the order was shipped | United Arab Emirates | Required | Non-empty text; standard country name |
| `shipping_region` | str |  | Geographic region to which the order was shipped (e.g. Europe, North America) | Middle East | Required | Non-empty text |
| `currency_code` | str |  | ISO 4217 currency code used for this order (e.g. USD, EUR) | AED | Required | 3-letter ISO code |
| `fx_rate_to_usd` | float64 |  | Foreign exchange rate used to convert the order total from local currency to USD | 3.67 | Required | Decimal > 0 |
| `items_count` | int64 |  | Total number of items in the order; equals SUM(order_items.quantity) for that order | 2 | Required | Integer >= 1 |
| `gross_amount_local` | float64 |  | Total order value before discounts in local currency; equals SUM(line_total_local + line_discount_local) | 954.35 | Required | Decimal > 0 |
| `discount_local` | float64 |  | Total discount applied to the order in local currency; equals SUM(order_items.line_discount_local) | 0.0 | Required | Decimal >= 0 |
| `shipping_fee_local` | float64 |  | Shipping fee charged for the order in local currency | 0.0 | Required | Decimal >= 0 |
| `tax_local` | float64 |  | Tax amount charged for the order in local currency | 47.72 | Required | Decimal >= 0 |
| `order_total_local` | float64 |  | Final order total in local currency = gross_amount_local - discount_local + shipping_fee_local + tax_local | 1002.07 | Required | Decimal > 0 |
| `order_total_usd` | float64 |  | Final order total converted to USD = order_total_local / fx_rate_to_usd | 273.04 | Required | Decimal > 0 |
| `order_status` | str |  | Current status of the order (e.g. Delivered, Cancelled). Returns only exist where status = Delivered | Shipped | Required | Non-empty categorical value; returns linked only to Delivered orders |
| `delivery_days` | float64 |  | Number of days from order placement to delivery; NULL if not yet delivered or cancelled | 1.0 | Optional | Integer >= 0 or NULL |

---

## Table: `order_items`

- **Rows:** 29,671  
- **Columns:** 11  

| Column | Data Type | PK / FK | Description | Example Value | Required | Validation Rule |
|--------|-----------|---------|-------------|---------------|----------|-----------------|
| `order_item_id` | str | Primary Key | Unique identifier for each line item within an order | ITM-000001 | Required | Must be unique; format ITM-XXXXXX |
| `order_id` | str | Foreign Key → orders.order_id | ID of the parent order this line item belongs to | ORD-000001 | Required | Must exist in orders.order_id |
| `product_id` | str | Foreign Key → products.product_id | ID of the product on this order line | PRD-0061 | Required | Must exist in products.product_id |
| `quantity` | int64 |  | Number of units of the product ordered on this line | 1 | Required | Integer >= 1; returns.quantity_returned must not exceed this |
| `unit_price_local` | float64 |  | Price per unit of the product in local currency at time of order | 42.78 | Required | Decimal > 0 |
| `line_discount_local` | float64 |  | Discount applied to this specific line in local currency | 0.0 | Required | Decimal >= 0 |
| `line_total_local` | float64 |  | Line total in local currency = quantity × unit_price_local - line_discount_local | 42.78 | Required | Decimal > 0 |
| `line_total_usd` | float64 |  | Line total converted to USD using the order's fx_rate_to_usd | 42.78 | Required | Decimal > 0 |
| `unit_cost_usd` | float64 |  | Cost per unit to the business in USD (matches products.unit_cost_usd at time of order) | 18.99 | Required | Decimal > 0 |
| `line_profit_usd` | float64 |  | Profit on this line in USD = line_total_usd - (quantity × unit_cost_usd) | 23.79 | Required | Decimal; can be negative if discounts are large |
| `currency_code` | str |  | ISO 4217 currency code used for local amounts on this line (matches parent order) | USD | Required | 3-letter ISO code |

---

## Table: `returns`

- **Rows:** 2,433  
- **Columns:** 15  

| Column | Data Type | PK / FK | Description | Example Value | Required | Validation Rule |
|--------|-----------|---------|-------------|---------------|----------|-----------------|
| `return_id` | str | Primary Key | Unique identifier for each return transaction | RET-000001 | Required | Must be unique; format RET-XXXXXX |
| `order_id` | str | Foreign Key → orders.order_id | ID of the original order associated with this return | ORD-003001 | Required | Must exist in orders.order_id; linked order must have status = Delivered |
| `order_item_id` | str | Foreign Key → order_items.order_item_id | ID of the specific order line item being returned | ITM-006348 | Required | Must exist in order_items.order_item_id |
| `product_id` | str | Foreign Key → products.product_id | ID of the product being returned | PRD-0016 | Required | Must exist in products.product_id |
| `customer_id` | str | Foreign Key → customers.customer_id | ID of the customer making the return | CST-00837 | Required | Must exist in customers.customer_id |
| `return_date` | str |  | Date the return was initiated by the customer | 30-01-2024 | Required | Valid date; must be on or after the original order_date |
| `return_month` | str |  | Year-month label of the return date (e.g. 2024-01), used for time-series analysis | 2024-01 | Required | Format YYYY-MM; derived from return_date |
| `days_to_return` | int64 |  | Number of days between the original order date and the return date | 28 | Required | Integer >= 0 |
| `quantity_returned` | int64 |  | Number of units returned; must not exceed the quantity on the original order line | 1 | Required | Integer >= 1; must be <= order_items.quantity for the same order_item_id |
| `return_reason` | str |  | Customer-stated reason for the return (e.g. Wrong size or fit, Damaged on arrival) | Changed mind | Required | Non-empty categorical value from predefined list |
| `item_condition` | str |  | Condition of the returned item when received (e.g. Damaged, Resellable) | Damaged | Required | Non-empty categorical value from predefined list |
| `refund_amount_local` | float64 |  | Refund amount issued to the customer in the original order's local currency | 12720.96 | Required | Decimal >= 0; must not exceed the order line total |
| `refund_amount_usd` | float64 |  | Refund amount converted to USD using the order's fx_rate_to_usd | 152.9 | Required | Decimal >= 0 |
| `restocked` | str |  | Whether the returned item was added back to inventory (Yes or No) | No | Required | One of: Yes, No |
| `currency_code` | str |  | ISO 4217 currency code for the refund local amounts (matches original order currency) | INR | Required | 3-letter ISO code |

---

