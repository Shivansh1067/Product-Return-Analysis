# Executive Insights & Recommendations Summary

**Project:** Product Returns and Refund Analysis  
**Dataset:** Global E-Commerce Orders & Returns (2024–2026)  
**Primary KPI Grain:** Item-Level Return Rate = `SUM(quantity_returned) / SUM(quantity) × 100`

---

## 1. Executive Headline Numbers

- **Overall Item-Level Return Rate (All Orders):** **6.90%** (`2,882` returned units out of `41,784` ordered units)
- **Delivered-Only Item-Level Return Rate:** **8.01%** (`2,882` returned units out of `35,994` delivered units)
- **Line-Level Return Rate:** **8.20%** (`2,433` return records across `29,671` order lines)
- **Order-Level Return Rate:** **15.88%** (`2,223` distinct orders with ≥1 return out of `14,000` orders)
- **Total Refund Exposure:** **$410,427.05 USD** (`5.79%` of `$7,086,398.17` gross line revenue)
- **Return Window:** Mean **15.94 days** (median **16.0 days**, range **2–30 days**)

---

## 2. Category & Subcategory Concentration

| Category | Products | Units Ordered | Units Returned | Return Rate % | Gross Revenue (USD) | Refund Issued (USD) | Share of Returned Units |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Apparel** | 90 | 10,881 | 1,435 | **13.19%** | $1,072,433.35 | $142,470.53 | **49.79%** |
| **Sports** | 45 | 5,530 | 410 | **7.41%** | $1,172,407.47 | $87,195.93 | 14.23% |
| **Home & Kitchen** | 45 | 5,435 | 257 | **4.73%** | $623,454.39 | $30,936.77 | 8.92% |
| **Toys & Games** | 45 | 5,425 | 250 | **4.61%** | $327,765.41 | $15,001.70 | 8.67% |
| **Beauty** | 45 | 5,494 | 218 | **3.97%** | $362,591.00 | $14,046.77 | 7.56% |
| **Electronics** | 75 | 9,019 | 312 | **3.46%** | $3,527,746.55 | $120,775.35 | 10.83% |

**Key Insights:**
1. **Apparel drives nearly half of all returned units:** With a **13.19%** item return rate (`15.34%` of delivered units), Apparel accounts for **49.79%** (`1,435 / 2,882`) of all returned units and **$142,470.53** in refunds. All four Apparel subcategories exceed 12%: Footwear (`13.60%`), Dresses (`13.33%`), Jackets (`12.94%`), and T-Shirts (`12.77%`).
2. **Electronics has the lowest rate but 2nd-highest dollar impact:** Electronics has only a **3.46%** unit return rate, yet high unit prices result in **$120,775.35** in refunds (`29.43%` of total refund dollars).
3. **Sports Cycling is the secondary hotspot:** Within Sports (`7.41%`), Cycling (`8.46%`) stands out, led by `PRD-0263 Vantia Cycling 0263` (`15.87%`, `$7,554.24` refunded).

---

## 3. Top 5 Return Reasons

| Rank | Return Reason | Return Events | Event Share | Units Returned | Refund (USD) |
|---:|---|---:|---:|---:|---:|
| **1** | **Wrong size or fit** | 719 | 29.55% | 838 | $116,858.82 |
| **2** | **Not as described** | 487 | 20.02% | 573 | $76,883.91 |
| **3** | **Changed mind** | 409 | 16.81% | 499 | $75,326.77 |
| **4** | **Damaged on arrival** | 312 | 12.82% | 372 | $53,315.92 |
| **5** | **Quality below expectation** | 302 | 12.41% | 361 | $53,355.87 |
| *6* | *Late delivery* | *204* | *8.38%* | *239* | *$34,685.76* |

- **Wrong size or fit** (`29.55%`) and **Not as described** (`20.02%`) together explain **49.57%** of all return transactions (`$193,742.73` in refunds).

---

## 4. Temporal, Regional & Operational Observations

1. **Temporal Stability Despite 5x Growth:** Monthly order volume grew from `155` orders (`2024-01`) to `766–807` orders/month (`2026-05/06`), while cohort return rates remained steady around the **6.90%** mean (`2024: 6.47%`, `2025: 7.13%`, `2026 H1: 6.84%`). Note that `2026-06` orders (`5.90%`) may have slight right-censoring for late-June deliveries whose 30-day return window extends past `2026-07-27`.
2. **Regional & Channel Differences:** Middle East (`7.50%`), Latin America (`7.22%`), and Europe (`7.15%`) show slightly higher return rates than Asia-Pacific (`6.35%`) and North America (`6.68%`). Web Store (`7.30%`) returns exceed Marketplace (`6.40%`) and Mobile App (`6.76%`).
3. **Warehouse Restocking Control Gap:** **366** return events (`445` units, `$65,968.07`) classified as `item_condition = 'Damaged'` were simultaneously marked `restocked = 'Yes'`, representing a critical reverse-logistics quality-control risk.

---

## 5. Actionable Recommendations & Limitations

1. **Apparel Fit & Sizing Overhaul (Target: `Wrong size or fit`, 29.55%):** Deploy interactive size charts, model measurements, and fit-feedback badges on top-returning Apparel SKUs (`PRD-0062` at `22.06%`, `PRD-0028` at `20.63%`, `PRD-0057` at `20.59%`).
2. **Product Listing Accuracy Audit (Target: `Not as described`, 20.02%):** Standardize product photography, fabric/material specs, and color calibration across Apparel and Sports Cycling listings.
3. **Enforce Warehouse Quarantine Rules:** Block `restocked = 'Yes'` on any return flagged as `Damaged` in the WMS/returns portal so defective units are routed to refurbishment or liquidation rather than re-shipped.
4. **Electronics & High-Ticket Pre-Shipment QA:** Prioritize pre-dispatch inspection and protective packaging for high-value Electronics and Cycling items where small return counts drive disproportionate dollar refunds.

**Limitations:** This dataset is synthetic (`Global E-Commerce Orders & Returns 2024–2026`), contains no customer review text or carrier tracking logs, and June 2026 cohorts may slightly understate 30-day returns near the `2026-07-27` cutoff.
