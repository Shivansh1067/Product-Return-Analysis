// =============================================================================
// PowerQuery_M_Scripts.pq
// Power Query M Templates to load cleaned CSV files from data/clean/
// Set the Power BI Parameter `ProjectRootPath` to your local folder path,
// e.g. "C:\Users\dream\Downloads\Product-Return-Analysis"
// =============================================================================

// --- 1. Dim_Products ---
let
    Source = Csv.Document(File.Contents(ProjectRootPath & "\data\clean\products_clean.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"product_id", type text},
        {"product_name", type text},
        {"category", type text},
        {"subcategory", type text},
        {"brand", type text},
        {"list_price_usd", type number},
        {"unit_cost_usd", type number},
        {"weight_kg", type number},
        {"launch_date", type date},
        {"is_active", type text}
    })
in
    TypedTable

// --- 2. Dim_Customers ---
let
    Source = Csv.Document(File.Contents(ProjectRootPath & "\data\clean\customers_clean.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"customer_id", type text},
        {"customer_name", type text},
        {"country", type text},
        {"region", type text},
        {"currency_code", type text},
        {"signup_date", type date},
        {"acquisition_channel", type text},
        {"preferred_device", type text},
        {"newsletter_opt_in", type text},
        {"first_order_date", type date},
        {"lifetime_orders", Int64.Type},
        {"lifetime_spend_usd", type number}
    })
in
    TypedTable

// --- 3. Fact_Orders ---
let
    Source = Csv.Document(File.Contents(ProjectRootPath & "\data\clean\orders_clean.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"order_id", type text},
        {"customer_id", type text},
        {"order_date", type date},
        {"order_month", type text},
        {"sales_channel", type text},
        {"device_type", type text},
        {"payment_method", type text},
        {"shipping_country", type text},
        {"shipping_region", type text},
        {"currency_code", type text},
        {"fx_rate_to_usd", type number},
        {"items_count", Int64.Type},
        {"gross_amount_local", type number},
        {"discount_local", type number},
        {"shipping_fee_local", type number},
        {"tax_local", type number},
        {"order_total_local", type number},
        {"order_total_usd", type number},
        {"order_status", type text},
        {"delivery_days", Int64.Type}
    })
in
    TypedTable

// --- 4. Fact_Order_Items ---
let
    Source = Csv.Document(File.Contents(ProjectRootPath & "\data\clean\order_items_clean.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"order_item_id", type text},
        {"order_id", type text},
        {"product_id", type text},
        {"quantity", Int64.Type},
        {"unit_price_local", type number},
        {"line_discount_local", type number},
        {"line_total_local", type number},
        {"line_total_usd", type number},
        {"unit_cost_usd", type number},
        {"line_profit_usd", type number},
        {"currency_code", type text}
    })
in
    TypedTable

// --- 5. Fact_Returns ---
let
    Source = Csv.Document(File.Contents(ProjectRootPath & "\data\clean\returns_clean.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(PromotedHeaders, {
        {"return_id", type text},
        {"order_id", type text},
        {"order_item_id", type text},
        {"product_id", type text},
        {"customer_id", type text},
        {"return_date", type date},
        {"return_month", type text},
        {"days_to_return", Int64.Type},
        {"quantity_returned", Int64.Type},
        {"return_reason", type text},
        {"item_condition", type text},
        {"refund_amount_local", type number},
        {"refund_amount_usd", type number},
        {"restocked", type text},
        {"currency_code", type text}
    })
in
    TypedTable
