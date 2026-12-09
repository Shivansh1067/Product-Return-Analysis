# Validation Checks & Acceptance Evidence

**Project:** Product Returns and Refund Analysis  
**Automated Suite:** [test_return_analysis.py](file:///C:/Users/dream/Downloads/Product-Return-Analysis/tests/test_return_analysis.py) (`5 tests passed in 1.850s`)  
**Excel Evidence:** [validation_checks.xlsx](file:///C:/Users/dream/Downloads/Product-Return-Analysis/tests/validation_checks.xlsx)

---

## 1. Five-Product Manual Verification (Acceptance Criterion)

Formula verified across Manual Excel, Python (`analysis_and_kpis.py`), Oracle SQL (`vw_product_return_rates`), and Power BI DAX (`[Item Return Rate %]`):

$$\text{Product Return Rate (\%)} = \frac{\sum \text{returns.quantity\_returned}}{\sum \text{order\_items.quantity}} \times 100$$

| Product ID | Product Name | Category | Subcategory | Order Lines | Units Ordered | Units Returned | Manual Formula | Python | Oracle SQL Logic | Power BI DAX | Variance | Status |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `PRD-0062` | Marlowe Dresse 0062 | Apparel | Dresses | 98 | 136 | 30 | `30 / 136 * 100` = **22.06%** | 22.06% | 22.06% | 22.06% | 0.00% | PASS |
| `PRD-0028` | Solstice Footwear 0028 | Apparel | Footwear | 84 | 126 | 26 | `26 / 126 * 100` = **20.63%** | 20.63% | 20.63% | 20.63% | 0.00% | PASS |
| `PRD-0263` | Vantia Cycling 0263 | Sports | Cycling | 93 | 126 | 20 | `20 / 126 * 100` = **15.87%** | 15.87% | 15.87% | 15.87% | 0.00% | PASS |
| `PRD-0224` | Northline Skincare 0224 | Beauty | Skincare | 78 | 110 | 14 | `14 / 110 * 100` = **12.73%** | 12.73% | 12.73% | 12.73% | 0.00% | PASS |
| `PRD-0120` | Northline Accessorie 0120 | Electronics | Accessories | 99 | 137 | 5 | `5 / 137 * 100` = **3.65%** | 3.65% | 3.65% | 3.65% | 0.00% | PASS |

---

## 2. Required Test Cases (TC-01, TC-02, TC-03) & Data Integrity Checks

| Test ID | Scenario | Real Dataset Result | Synthetic Unit Test Result | Status |
|---|---|---|---|---|
| **TC-01** | Return without matching order (Orphan return) | **0** orphan rows across 2,433 returns; 100% FK match (`orders`, `order_items`, `products`, `customers`). Logged in `data/clean/orphan_returns_log.csv`. | Injected `RET-999999` (`ORD-999999`, `ITM-999999`); `detect_orphan_returns()` flagged it with `missing_order_id;missing_order_item_id` and excluded it from valid-order totals. | **PASS** |
| **TC-02** | Partial return (`quantity_returned < quantity`) | **368** partial line returns identified and preserved (`2,065` full line returns). Unreturned units retained accurately in `net_units_retained`. | Tested `quantity=4, quantity_returned=1` -> `net_units_retained=3`, `is_partial_return="Yes"`, rate `25.00%`. | **PASS** |
| **TC-03** | Repeated returns (multiple return events) | **0** `order_item_id`s with >1 return row; **203** `order_id`s with >1 return row; **583** `customer_id`s with >1 return row (max 6). | Tested 2 return events (`1 + 2 = 3` returned out of `4` ordered) on 1 `order_item_id` -> `return_event_count=2`, `quantity_returned=3`, `net_units_retained=1` without inflating ordered quantity. | **PASS** |
| **CHK-01** | Duplicate PKs & duplicate rows | **0** duplicate rows and **0** duplicate PKs across all 5 tables (49,449 rows). | Verified `is_unique` assertions across all 5 tables. | **PASS** |
| **CHK-02** | Missing join keys & structural NULLs | **0** NULLs in PKs/FKs; `customers.first_order_date` has 34 NULLs (all `lifetime_orders = 0`); `orders.delivery_days` has 1,246 NULLs (all `Cancelled` or `Processing`). | Verified in `data_cleaning.py`. | **PASS** |
| **CHK-03** | Invalid or over-returned quantities | **0** rows with `quantity_returned < 1` or `quantity_returned > quantity`. | Verified in `inspect_dataset.py` and `data_cleaning.py`. | **PASS** |
| **CHK-04** | Date parsing & chronological checks | All `DD-MM-YYYY` dates parsed to ISO `YYYY-MM-DD` (0 failures); 0 orders before `signup_date`; 0 returns before `order_date`. | Verified in `data_cleaning.py`. | **PASS** |
| **CHK-05** | Operational QA: Damaged yet Restocked | **366** returns (`445` units, `$65,968.07`) have `item_condition = 'Damaged'` and `restocked = 'Yes'`. | Flagged in `data/clean/data_quality_flags.csv` & Oracle view `vw_damaged_restocked_audit`. | **FLAGGED** |
