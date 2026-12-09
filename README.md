# Product Returns and Refund Analysis

## Project Objective

Analyze retail e-commerce order and product return data to quantify item-level and order-level return rates, identify high-return products and categories, rank the top five return reasons, audit orphan/partial/repeated returns, and surface actionable operational recommendations.

This project answers six core business questions using **authentic, reconciled results** across Python, Oracle SQL, Excel, and Power BI:

1. **What is the overall product return rate?**  
   **6.90%** item-level return rate across all ordered units (`2,882 / 41,784` units), or **8.01%** across delivered units (`2,882 / 35,994`). Total refunds issued: **$410,427.05 USD** (`5.79%` of `$7,086,398.17` gross line revenue).
2. **Which products have the highest return rates?**  
   Led by Apparel SKUs: `PRD-0062 Marlowe Dresse 0062` (**22.06%**), `PRD-0028 Solstice Footwear 0028` (**20.63%**), `PRD-0057 Tanuki Dresse 0057` (**20.59%**), `PRD-0068 Tanuki T-Shirt 0068` (**20.00%**), and `PRD-0039 Northline Dresse 0039` (**19.83%**).
3. **Which product categories experience the most returns?**  
   **Apparel** leads at **13.19%** (`1,435 / 10,881` units; **49.79%** of all returned units), followed by **Sports** (**7.41%**), **Home & Kitchen** (**4.73%**), **Toys & Games** (**4.61%**), **Beauty** (**3.97%**), and **Electronics** (**3.46%**, yet 2nd-highest refund dollars at `$120,775.35`).
4. **What are the top five return reasons?**  
   1) **Wrong size or fit** (`719` events, `29.55%`), 2) **Not as described** (`487`, `20.02%`), 3) **Changed mind** (`409`, `16.81%`), 4) **Damaged on arrival** (`312`, `12.82%`), 5) **Quality below expectation** (`302`, `12.41%`). *(6th: Late delivery, `204` events, `8.38%`.)*
5. **Are return rates increasing or decreasing over time?**  
   Cohort return rates remain stable around the **6.90%** mean (`2024: 6.47%`, `2025: 7.13%`, `2026 H1: 6.84%`) even as monthly order volume grows ~5x from `155` orders (`2024-01`) to `766–807` orders/month (`2026-05/06`).
6. **What operational gaps should the business investigate first?**  
   Apparel sizing/fit (`49.79%` of returned units), listing accuracy (`20.02%` Not as described), and **366 return events (`445` units, `$65,968.07`) marked `item_condition = 'Damaged'` yet `restocked = 'Yes'`**.

---

## Project Stage: Complete (P4 – P11 Implemented & Verified)

| Phase | Deliverable | Status |
|---|---|---|
| **P4 — Dataset Selection** | `Global E-Commerce Orders & Returns 2024–2026` (5 CSVs, 49,449 rows) | ✅ Complete |
| **P5 — Inspection & Dictionary** | [dataset_profile.xlsx](reports/dataset_profile.xlsx), [Data_Dictionary.md](documentation/Data_Dictionary.md), [Data_Model.png](documentation/Data_Model.png) | ✅ Complete |
| **P6 — Python Cleaning** | [data_cleaning.py](python/data_cleaning.py) → `data/clean/` (raw files untouched) | ✅ Complete |
| **P7 — Oracle SQL** | [01_ddl.sql](sql/01_ddl.sql), [02_load.sql](sql/02_load.sql), [03_analysis_queries.sql](sql/03_analysis_queries.sql), [04_views.sql](sql/04_views.sql) | ✅ Complete |
| **P8 — KPI Analysis & BI** | [analysis_and_kpis.py](python/analysis_and_kpis.py), [DAX_Measures.dax](powerbi/DAX_Measures.dax), [dashboard_preview.html](powerbi/dashboard_preview.html) | ✅ Complete |
| **P9/P10 — Validation & Tests** | [test_return_analysis.py](tests/test_return_analysis.py), [validation_checks.xlsx](tests/validation_checks.xlsx), [validation_checks.md](tests/validation_checks.md) | ✅ Complete |
| **P11 — Documentation & Reports** | [Project_Synopsis.docx](documentation/Project_Synopsis.docx), [SRS.docx](documentation/SRS.docx), [Final_Project_Report.docx](documentation/Final_Project_Report.docx), [data_quality_report.docx](reports/data_quality_report.docx), [insights_summary.docx](reports/insights_summary.docx) | ✅ Complete |

---

## Dataset Source & Licensing

| Field | Detail |
|---|---|
| **Title** | Global E-Commerce Orders & Returns 2024–2026 |
| **Publisher** | Prime Levels (`prime-levels.com`) |
| **Source URL** | https://prime-levels.com/data-hub/global-ecommerce-orders-returns-2024-2026 |
| **Dataset Type** | Synthetic (simulated data for analytics practice) |
| **License / Terms** | Proprietary — permitted for internal analysis and educational/portfolio use; do not redistribute raw CSVs publicly without reviewing Prime Levels Terms of Service. |

---

## Repository Structure

```text
Product-Return-Analysis/
├── data/
│   ├── raw/                        # Original unmodified CSV files (49,449 rows)
│   └── clean/                      # Cleaned CSVs, merged grain table, orphan & QA flag logs
├── documentation/
│   ├── Project_Synopsis.docx       # Section 2 Synopsis (fill student metadata before portal upload)
│   ├── SRS.docx                    # Section 3 Software Requirements Specification
│   ├── Final_Project_Report.docx   # Section 11 Academic Final Report with embedded charts & ERD
│   ├── Data_Dictionary.md          # Verified column-level data dictionary
│   ├── Data_Model.png              # Visual Entity-Relationship Diagram
│   ├── data_model_preview.md       # Mermaid ERD & schema grain documentation
│   └── dataset_README.txt          # Original publisher dataset documentation
├── notebooks/
│   └── exploration_and_validation.ipynb
├── powerbi/
│   ├── DAX_Measures.dax            # Production Power BI DAX measures
│   ├── PowerQuery_M_Scripts.pq     # Power Query M templates for data/clean/
│   ├── Dashboard_Specification.md  # Guide to save Product_Returns_Analysis.pbix in Power BI Desktop
│   └── dashboard_preview.html      # Interactive browser executive dashboard
├── python/
│   ├── inspect_dataset.py          # P4/P5 raw profiling script
│   ├── create_data_dictionary.py   # P5 data dictionary generator
│   ├── data_cleaning.py            # P6 cleaning, validation, and integration pipeline
│   └── analysis_and_kpis.py        # P8 KPI calculation and Excel/JSON export
├── reports/
│   ├── figures/                    # Rendered PNG charts (category, top 5 reasons, monthly trend)
│   ├── data_quality_report.docx    # Also available as data_quality_report.md
│   ├── insights_summary.docx       # Also available as insights_summary.md
│   ├── dataset_profile.xlsx
│   ├── data_dictionary.xlsx
│   ├── kpi_summary.xlsx
│   └── kpi_metrics.json
├── sql/
│   ├── ctl/                        # SQL*Loader control files for cleaned CSVs
│   ├── 01_ddl.sql                  # Oracle DDL (5 tables + stg_returns + return_audit_exceptions)
│   ├── 02_load.sql                  # SQL*Loader / SQLcl instructions & post-load verification
│   ├── 03_analysis_queries.sql     # 11 analytical & validation queries
│   └── 04_views.sql                # 8 reusable Oracle analytical views
├── tests/
│   ├── test_return_analysis.py     # Unit & SQL-reconciliation tests (TC-01, TC-02, TC-03, 5-product)
│   ├── validation_checks.xlsx      # Live-formula 5-product check & test log
│   └── validation_checks.md
└── README.md
```

---

## How to Run End-to-End

```bash
# 1. Clone the repository & install Python dependencies
git clone https://github.com/<your-username>/Product-Return-Analysis.git
cd Product-Return-Analysis
pip install -r requirements.txt

# 2. Place the 5 downloaded dataset CSVs into data/raw/
#    (customers.csv, products.csv, orders.csv, order_items.csv, returns.csv)

# 3. Profile raw dataset (read-only on data/raw/)
python python/inspect_dataset.py

# 4. Clean, validate, and build merged analytical table in data/clean/
python python/data_cleaning.py

# 5. Compute all KPI tables and export reports/kpi_summary.xlsx
python python/analysis_and_kpis.py

# 6. Run automated validation suite (TC-01, TC-02, TC-03, SQL reconciliation, 5-product check)
python -m unittest tests/test_return_analysis.py -v
```

### Oracle SQL Execution
1. Run `sql/01_ddl.sql` in Oracle Database (19c / 21c / 23ai).
2. Load `data/clean/*_clean.csv` using `sqlldr` with `sql/ctl/*.ctl` or SQLcl `LOAD` per `sql/02_load.sql`, then execute `sql/02_load.sql` to populate `returns` and verify row counts.
3. Run `sql/04_views.sql` to create the 8 reporting views, then run `sql/03_analysis_queries.sql`.

### Power BI Desktop
- Open `powerbi/dashboard_preview.html` in any browser for an immediate interactive preview, or follow `powerbi/Dashboard_Specification.md` with `powerbi/PowerQuery_M_Scripts.pq` and `powerbi/DAX_Measures.dax` in Power BI Desktop to save `powerbi/Product_Returns_Analysis.pbix`.
