"""
analysis_and_kpis.py
P8 — Analytical KPI Computation and Export
Project: Product Returns and Refund Analysis

Reads cleaned CSV files from data/clean/, computes all project KPIs using
standardized definitions, performs 5-product verification extraction, and
saves structured outputs to reports/kpi_summary.xlsx and reports/kpi_metrics.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
REPORTS_DIR = PROJECT_ROOT / "reports"

FIVE_VERIFICATION_PRODUCTS: List[str] = [
    "PRD-0062",  # Marlowe Dresse 0062 (Apparel - Dresses)
    "PRD-0028",  # Solstice Footwear 0028 (Apparel - Footwear)
    "PRD-0263",  # Vantia Cycling 0263 (Sports - Cycling)
    "PRD-0224",  # Northline Skincare 0224 (Beauty - Skincare)
    "PRD-0120",  # Northline Accessorie 0120 (Electronics - Accessories)
]


def load_clean_data(clean_dir: Path) -> Dict[str, pd.DataFrame]:
    """Load cleaned CSV tables produced by data_cleaning.py."""
    return {
        "customers": pd.read_csv(clean_dir / "customers_clean.csv"),
        "products": pd.read_csv(clean_dir / "products_clean.csv"),
        "orders": pd.read_csv(clean_dir / "orders_clean.csv"),
        "order_items": pd.read_csv(clean_dir / "order_items_clean.csv"),
        "returns": pd.read_csv(clean_dir / "returns_clean.csv"),
        "merged": pd.read_csv(clean_dir / "order_item_returns_merged.csv"),
    }


def compute_all_kpis(data: Dict[str, pd.DataFrame]) -> dict:
    """Compute overall, product, category, reason, trend, and verification KPIs."""
    orders = data["orders"]
    order_items = data["order_items"]
    returns = data["returns"]
    merged = data["merged"]
    products = data["products"]

    total_orders = int(len(orders))
    delivered_orders = int((orders["order_status"] == "Delivered").sum())
    orders_with_return = int(returns["order_id"].nunique())

    total_order_lines = int(len(order_items))
    total_return_events = int(len(returns))

    total_units_ordered = int(merged["quantity"].sum())
    delivered_units_ordered = int(merged.loc[merged["order_status"] == "Delivered", "quantity"].sum())
    total_units_returned = int(merged["quantity_returned"].sum())

    total_line_revenue_usd = round(float(merged["line_total_usd"].sum()), 2)
    delivered_line_revenue_usd = round(
        float(merged.loc[merged["order_status"] == "Delivered", "line_total_usd"].sum()), 2
    )
    total_refund_usd = round(float(returns["refund_amount_usd"].sum()), 2)

    overall = {
        "total_customers": int(len(data["customers"])),
        "total_products": int(len(products)),
        "total_orders": total_orders,
        "delivered_orders": delivered_orders,
        "orders_with_return": orders_with_return,
        "total_order_lines": total_order_lines,
        "total_return_events": total_return_events,
        "total_units_ordered": total_units_ordered,
        "delivered_units_ordered": delivered_units_ordered,
        "total_units_returned": total_units_returned,
        "net_units_retained": total_units_ordered - total_units_returned,
        "item_return_rate_pct": round(total_units_returned / total_units_ordered * 100, 2),
        "delivered_item_return_rate_pct": round(total_units_returned / delivered_units_ordered * 100, 2),
        "line_return_rate_pct": round(total_return_events / total_order_lines * 100, 2),
        "order_return_rate_pct": round(orders_with_return / total_orders * 100, 2),
        "delivered_order_return_rate_pct": round(orders_with_return / delivered_orders * 100, 2),
        "total_line_revenue_usd": total_line_revenue_usd,
        "delivered_line_revenue_usd": delivered_line_revenue_usd,
        "total_refund_usd": total_refund_usd,
        "refund_to_revenue_pct": round(total_refund_usd / total_line_revenue_usd * 100, 2),
        "avg_days_to_return": round(float(returns["days_to_return"].mean()), 2),
        "median_days_to_return": round(float(returns["days_to_return"].median()), 2),
    }

    # Category return rates
    category_df = (
        merged.groupby("category", as_index=False)
        .agg(
            products_count=("product_id", "nunique"),
            order_lines=("order_item_id", "count"),
            units_ordered=("quantity", "sum"),
            units_returned=("quantity_returned", "sum"),
            return_events=("return_event_count", "sum"),
            revenue_usd=("line_total_usd", "sum"),
            refund_usd=("refund_amount_usd", "sum"),
        )
    )
    category_df["return_rate_pct"] = (category_df["units_returned"] / category_df["units_ordered"] * 100).round(2)
    category_df["refund_rate_pct"] = (category_df["refund_usd"] / category_df["revenue_usd"] * 100).round(2)
    category_df["share_of_returned_units_pct"] = (
        category_df["units_returned"] / category_df["units_returned"].sum() * 100
    ).round(2)
    category_df["revenue_usd"] = category_df["revenue_usd"].round(2)
    category_df["refund_usd"] = category_df["refund_usd"].round(2)
    category_df = category_df.sort_values("return_rate_pct", ascending=False).reset_index(drop=True)

    # Subcategory return rates
    subcategory_df = (
        merged.groupby(["category", "subcategory"], as_index=False)
        .agg(
            units_ordered=("quantity", "sum"),
            units_returned=("quantity_returned", "sum"),
            return_events=("return_event_count", "sum"),
            revenue_usd=("line_total_usd", "sum"),
            refund_usd=("refund_amount_usd", "sum"),
        )
    )
    subcategory_df["return_rate_pct"] = (
        subcategory_df["units_returned"] / subcategory_df["units_ordered"] * 100
    ).round(2)
    subcategory_df["revenue_usd"] = subcategory_df["revenue_usd"].round(2)
    subcategory_df["refund_usd"] = subcategory_df["refund_usd"].round(2)
    subcategory_df = subcategory_df.sort_values("return_rate_pct", ascending=False).reset_index(drop=True)

    # Product return rates
    product_df = (
        merged.groupby(["product_id", "product_name", "category", "subcategory", "brand"], as_index=False)
        .agg(
            order_lines=("order_item_id", "count"),
            units_ordered=("quantity", "sum"),
            units_returned=("quantity_returned", "sum"),
            return_events=("return_event_count", "sum"),
            revenue_usd=("line_total_usd", "sum"),
            refund_usd=("refund_amount_usd", "sum"),
        )
    )
    product_df["return_rate_pct"] = (product_df["units_returned"] / product_df["units_ordered"] * 100).round(2)
    product_df["revenue_usd"] = product_df["revenue_usd"].round(2)
    product_df["refund_usd"] = product_df["refund_usd"].round(2)
    product_df = product_df.sort_values(["return_rate_pct", "units_returned"], ascending=[False, False]).reset_index(drop=True)

    # Return reasons (all 6 + top 5)
    reasons_df = (
        returns.groupby("return_reason", as_index=False)
        .agg(
            return_events=("return_id", "count"),
            units_returned=("quantity_returned", "sum"),
            refund_usd=("refund_amount_usd", "sum"),
            avg_days_to_return=("days_to_return", "mean"),
        )
        .sort_values("return_events", ascending=False)
        .reset_index(drop=True)
    )
    reasons_df["rank"] = reasons_df.index + 1
    reasons_df["event_share_pct"] = (reasons_df["return_events"] / len(returns) * 100).round(2)
    reasons_df["unit_share_pct"] = (reasons_df["units_returned"] / returns["quantity_returned"].sum() * 100).round(2)
    reasons_df["refund_usd"] = reasons_df["refund_usd"].round(2)
    reasons_df["avg_days_to_return"] = reasons_df["avg_days_to_return"].round(2)
    top5_reasons_df = reasons_df.head(5).copy()

    # Monthly trend by order_month (cohort return rate) + return_month volume
    monthly_order_df = (
        merged.groupby("order_month", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            units_ordered=("quantity", "sum"),
            units_returned_cohort=("quantity_returned", "sum"),
            revenue_usd=("line_total_usd", "sum"),
            refund_usd_cohort=("refund_amount_usd", "sum"),
        )
        .sort_values("order_month")
        .reset_index(drop=True)
    )
    monthly_order_df["cohort_return_rate_pct"] = (
        monthly_order_df["units_returned_cohort"] / monthly_order_df["units_ordered"] * 100
    ).round(2)
    monthly_order_df["revenue_usd"] = monthly_order_df["revenue_usd"].round(2)
    monthly_order_df["refund_usd_cohort"] = monthly_order_df["refund_usd_cohort"].round(2)

    monthly_return_df = (
        returns.groupby("return_month", as_index=False)
        .agg(
            return_events=("return_id", "count"),
            units_returned=("quantity_returned", "sum"),
            refund_usd=("refund_amount_usd", "sum"),
        )
        .sort_values("return_month")
        .reset_index(drop=True)
    )
    monthly_return_df["refund_usd"] = monthly_return_df["refund_usd"].round(2)

    # Region & sales channel breakdowns
    region_df = (
        merged.groupby("shipping_region", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            units_ordered=("quantity", "sum"),
            units_returned=("quantity_returned", "sum"),
            revenue_usd=("line_total_usd", "sum"),
            refund_usd=("refund_amount_usd", "sum"),
        )
    )
    region_df["return_rate_pct"] = (region_df["units_returned"] / region_df["units_ordered"] * 100).round(2)
    region_df["revenue_usd"] = region_df["revenue_usd"].round(2)
    region_df["refund_usd"] = region_df["refund_usd"].round(2)
    region_df = region_df.sort_values("return_rate_pct", ascending=False).reset_index(drop=True)

    channel_df = (
        merged.groupby("sales_channel", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            units_ordered=("quantity", "sum"),
            units_returned=("quantity_returned", "sum"),
            revenue_usd=("line_total_usd", "sum"),
            refund_usd=("refund_amount_usd", "sum"),
        )
    )
    channel_df["return_rate_pct"] = (channel_df["units_returned"] / channel_df["units_ordered"] * 100).round(2)
    channel_df["revenue_usd"] = channel_df["revenue_usd"].round(2)
    channel_df["refund_usd"] = channel_df["refund_usd"].round(2)
    channel_df = channel_df.sort_values("return_rate_pct", ascending=False).reset_index(drop=True)

    # Condition x restocked matrix
    condition_df = (
        returns.groupby(["item_condition", "restocked"], as_index=False)
        .agg(
            return_events=("return_id", "count"),
            units_returned=("quantity_returned", "sum"),
            refund_usd=("refund_amount_usd", "sum"),
        )
    )
    condition_df["refund_usd"] = condition_df["refund_usd"].round(2)

    # 5-product verification subset
    five_prod_df = product_df[product_df["product_id"].isin(FIVE_VERIFICATION_PRODUCTS)].copy()
    five_prod_df["sort_order"] = five_prod_df["product_id"].apply(lambda x: FIVE_VERIFICATION_PRODUCTS.index(x))
    five_prod_df = five_prod_df.sort_values("sort_order").drop(columns=["sort_order"]).reset_index(drop=True)

    return {
        "overall": overall,
        "category": category_df,
        "subcategory": subcategory_df,
        "product": product_df,
        "reasons": reasons_df,
        "top5_reasons": top5_reasons_df,
        "monthly_order": monthly_order_df,
        "monthly_return": monthly_return_df,
        "region": region_df,
        "channel": channel_df,
        "condition": condition_df,
        "five_products": five_prod_df,
    }


def export_reports(kpis: dict) -> None:
    """Save KPI summary workbook and JSON payload to reports/."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    xlsx_path = REPORTS_DIR / "kpi_summary.xlsx"

    overall_df = pd.DataFrame(
        [{"Metric": k, "Value": v} for k, v in kpis["overall"].items()]
    )

    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        overall_df.to_excel(writer, sheet_name="1_Overall_KPIs", index=False)
        kpis["category"].to_excel(writer, sheet_name="2_Category_Returns", index=False)
        kpis["subcategory"].to_excel(writer, sheet_name="3_Subcategory_Returns", index=False)
        kpis["product"].head(25).to_excel(writer, sheet_name="4_Top25_Products", index=False)
        kpis["top5_reasons"].to_excel(writer, sheet_name="5_Top5_Reasons", index=False)
        kpis["reasons"].to_excel(writer, sheet_name="6_All_Reasons", index=False)
        kpis["monthly_order"].to_excel(writer, sheet_name="7_Monthly_Cohort", index=False)
        kpis["monthly_return"].to_excel(writer, sheet_name="8_Monthly_Returns", index=False)
        kpis["region"].to_excel(writer, sheet_name="9_Region_Breakdown", index=False)
        kpis["channel"].to_excel(writer, sheet_name="10_Channel_Breakdown", index=False)
        kpis["condition"].to_excel(writer, sheet_name="11_Condition_Restock", index=False)
        kpis["five_products"].to_excel(writer, sheet_name="12_Five_Product_Check", index=False)

    json_payload = {
        "overall": kpis["overall"],
        "category": kpis["category"].to_dict(orient="records"),
        "subcategory": kpis["subcategory"].to_dict(orient="records"),
        "top10_products": kpis["product"].head(10).to_dict(orient="records"),
        "top5_reasons": kpis["top5_reasons"].to_dict(orient="records"),
        "all_reasons": kpis["reasons"].to_dict(orient="records"),
        "monthly_order": kpis["monthly_order"].to_dict(orient="records"),
        "monthly_return": kpis["monthly_return"].to_dict(orient="records"),
        "region": kpis["region"].to_dict(orient="records"),
        "channel": kpis["channel"].to_dict(orient="records"),
        "condition": kpis["condition"].to_dict(orient="records"),
        "five_products": kpis["five_products"].to_dict(orient="records"),
    }
    (REPORTS_DIR / "kpi_metrics.json").write_text(
        json.dumps(json_payload, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    data = load_clean_data(CLEAN_DIR)
    kpis = compute_all_kpis(data)
    export_reports(kpis)
    print("Saved reports/kpi_summary.xlsx and reports/kpi_metrics.json")
    print("Overall Item-Level Return Rate:", f"{kpis['overall']['item_return_rate_pct']}%")
    print("Delivered-Only Item-Level Return Rate:", f"{kpis['overall']['delivered_item_return_rate_pct']}%")
    print("Top 5 Return Reasons:")
    print(kpis["top5_reasons"][["rank", "return_reason", "return_events", "units_returned", "refund_usd"]].to_string(index=False))
