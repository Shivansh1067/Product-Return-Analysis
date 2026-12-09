# Power BI Dashboard Specification

**Target File:** `powerbi/Product_Returns_Analysis.pbix`  
**Note:** Power BI Desktop is not installed in the current automated build environment, so this directory provides the complete DAX measures ([DAX_Measures.dax](file:///C:/Users/dream/Downloads/Product-Return-Analysis/powerbi/DAX_Measures.dax)), Power Query M scripts ([PowerQuery_M_Scripts.pq](file:///C:/Users/dream/Downloads/Product-Return-Analysis/powerbi/PowerQuery_M_Scripts.pq)), and interactive HTML prototype ([dashboard_preview.html](file:///C:/Users/dream/Downloads/Product-Return-Analysis/powerbi/dashboard_preview.html)). Open Power BI Desktop to bind the M queries or Oracle SQL views and save `Product_Returns_Analysis.pbix`.

---

## 1. Data Model & Active Relationships

To prevent ambiguous filter paths in Power BI:
- **Active relationships (Single-direction, `1:*`):**
  - `customers[customer_id]` → `orders[customer_id]` (Active)
  - `orders[order_id]` → `order_items[order_id]` (Active)
  - `products[product_id]` → `order_items[product_id]` (Active)
  - `order_items[order_item_id]` → `returns[order_item_id]` (Active)
- **Inactive relationships** (kept inactive to avoid cyclic ambiguity; activate via `USERELATIONSHIP` only if needed):
  - `orders[order_id]` → `returns[order_id]` (Inactive)
  - `products[product_id]` → `returns[product_id]` (Inactive)
  - `customers[customer_id]` → `returns[customer_id]` (Inactive)

Because `products` filters `order_items` and `order_items` filters `returns`, slicing by `products[category]` or `orders[shipping_region]` automatically filters both numerator (`[Total Units Returned]`) and denominator (`[Total Units Ordered]`) consistently!

---

## 2. Dashboard Pages & Visuals

### Page 1: Executive Overview
- **KPI Cards:**
  - Item Return Rate: **6.90%** (`2,882 / 41,784` units)
  - Delivered Item Return Rate: **8.01%** (`2,882 / 35,994` units)
  - Total Refund Issued: **$410,427.05** (`5.79%` of gross line revenue)
  - Total Return Events: **2,433** (`15.88%` order-level rate)
  - Avg Days to Return: **15.94 days**
- **Visuals:**
  - **Clustered Bar Chart:** Category Return Rate % (Apparel `13.19%`, Sports `7.41%`, Home & Kitchen `4.73%`, Toys & Games `4.61%`, Beauty `3.97%`, Electronics `3.46%`)
  - **Horizontal Bar Chart (Top N = 5 Filter):** Top 5 Return Reasons (`Wrong size or fit` 719, `Not as described` 487, `Changed mind` 409, `Damaged on arrival` 312, `Quality below expectation` 302)
  - **Line + Column Combo Chart:** Monthly Order-Cohort Return Rate % vs. Units Ordered (`2024-01` to `2026-06`)
- **Slicers:** `Category`, `Shipping Region`, `Sales Channel`, `Order Year`, `Order Status`

### Page 2: Product & Subcategory Drill-Down
- **Matrix Visual with Hierarchy:** `Category` → `Subcategory` → `Product Name`
  - Values: `Total Units Ordered`, `Total Units Returned`, `Item Return Rate %`, `Gross Line Revenue USD`, `Total Refund USD`
- **Top 10 High-Return Products Table:** Highlighting `PRD-0062 Marlowe Dresse 0062` (`22.06%`), `PRD-0028 Solstice Footwear 0028` (`20.63%`), `PRD-0057 Tanuki Dresse 0057` (`20.59%`), `PRD-0068 Tanuki T-Shirt 0068` (`20.00%`), `PRD-0039 Northline Dresse 0039` (`19.83%`).

### Page 3: Operations, Refund Quality & Data Audit
- **Matrix:** `item_condition` × `restocked` (highlighting the **366** `Damaged` return events marked `restocked = Yes`, `$65,968.07`)
- **Card / Audit Table:** Orphan Returns Count (`0` verified), Partial Line Returns (`368`), Multi-Return Orders (`203`), Repeat-Return Customers (`583`)
- **Five-Product Manual Reconciliation Table:** `PRD-0062`, `PRD-0028`, `PRD-0263`, `PRD-0224`, `PRD-0120`.
