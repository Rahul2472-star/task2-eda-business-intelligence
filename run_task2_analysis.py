from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
TASK1_CLEANED_PATH = PROJECT_ROOT / "task1_data_wrangling" / "output" / "cleaned_sales_transactions.csv"
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
SUMMARY_DIR = OUTPUT_DIR / "summary_tables"
SQL_DIR = BASE_DIR / "sql"

LOCAL_DATA_PATH = DATA_DIR / "cleaned_sales_transactions.csv"
DB_PATH = OUTPUT_DIR / "task2_sales_analysis.db"
EDA_REPORT_PATH = OUTPUT_DIR / "eda_report.md"
SQL_FILE_PATH = SQL_DIR / "business_questions.sql"
SQL_RESULTS_PATH = OUTPUT_DIR / "sql_query_results.md"
DASHBOARD_JSON_PATH = OUTPUT_DIR / "dashboard_data.json"


def ensure_dirs() -> None:
    for path in (DATA_DIR, OUTPUT_DIR, SUMMARY_DIR, SQL_DIR):
        path.mkdir(parents=True, exist_ok=True)


def markdown_table(headers: list[str], rows: list[list[object]]) -> str:
    def fmt(value: object) -> str:
        if pd.isna(value):
            return ""
        if isinstance(value, float):
            return f"{value:.2f}"
        return str(value)

    prepared = [[fmt(value) for value in row] for row in rows]
    widths = [len(header) for header in headers]
    for row in prepared:
        widths = [max(width, len(value)) for width, value in zip(widths, row)]

    header_line = "| " + " | ".join(header.ljust(width) for header, width in zip(headers, widths)) + " |"
    divider = "| " + " | ".join("-" * width for width in widths) + " |"
    body = ["| " + " | ".join(value.ljust(width) for value, width in zip(row, widths)) + " |" for row in prepared]
    return "\n".join([header_line, divider, *body])


def df_to_markdown(df: pd.DataFrame, max_rows: int | None = None) -> str:
    view = df.head(max_rows) if max_rows else df
    return markdown_table(list(view.columns), view.astype(object).values.tolist())


def money(value: float) -> str:
    return f"{value:,.2f}"


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def clean_json_value(value: object) -> object:
    if isinstance(value, dict):
        return {key: clean_json_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [clean_json_value(item) for item in value]
    if pd.isna(value):
        return None
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.bool_):
        return bool(value)
    return value


def load_dataset() -> pd.DataFrame:
    if TASK1_CLEANED_PATH.exists():
        df = pd.read_csv(TASK1_CLEANED_PATH)
        df.to_csv(LOCAL_DATA_PATH, index=False)
    elif LOCAL_DATA_PATH.exists():
        df = pd.read_csv(LOCAL_DATA_PATH)
    else:
        raise FileNotFoundError(
            "Could not find Task 1 cleaned dataset. Expected "
            f"{TASK1_CLEANED_PATH} or {LOCAL_DATA_PATH}."
        )

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["date_of_birth"] = pd.to_datetime(df["date_of_birth"], errors="coerce")
    df["customer_age"] = pd.to_numeric(df["customer_age"], errors="coerce")
    df["is_returned"] = df["is_returned"].astype(bool)
    df["is_delivered"] = df["order_status"].eq("Delivered")
    df["is_cancelled"] = df["order_status"].eq("Cancelled")
    df["realized_sales"] = np.where(df["is_delivered"], df["net_sales"], 0).round(2)
    df["returned_sales"] = np.where(df["order_status"].eq("Returned"), df["net_sales"], 0).round(2)
    df["cancelled_sales"] = np.where(df["is_cancelled"], df["net_sales"], 0).round(2)
    df["discount_bucket"] = pd.cut(
        df["discount_pct"],
        bins=[-0.01, 0.0, 0.05, 0.10, 0.15, 0.50],
        labels=["0%", "1-5%", "6-10%", "11-15%", "16-50%"],
    ).astype(str)
    return df


def save_sqlite_database(df: pd.DataFrame) -> None:
    sqlite_df = df.copy()
    for col in ("order_date", "date_of_birth"):
        sqlite_df[col] = sqlite_df[col].dt.strftime("%Y-%m-%d")

    with sqlite3.connect(DB_PATH) as conn:
        sqlite_df.to_sql("transactions", conn, if_exists="replace", index=False)


def run_sql_queries() -> dict[str, dict[str, object]]:
    queries: dict[str, dict[str, str]] = {
        "Q1 Monthly revenue and order trend": {
            "question": "What is the monthly order, customer, and realized revenue trend?",
            "sql": """
SELECT
    order_month,
    COUNT(*) AS orders,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(SUM(realized_sales), 2) AS realized_sales,
    ROUND(AVG(net_sales), 2) AS avg_order_value
FROM transactions
GROUP BY order_month
ORDER BY order_month;
""".strip(),
        },
        "Q2 Top 5 products by revenue": {
            "question": "Which products produced the highest delivered revenue?",
            "sql": """
SELECT
    product_name,
    product_category,
    COUNT(*) AS orders,
    SUM(quantity) AS units_sold,
    ROUND(SUM(realized_sales), 2) AS realized_sales
FROM transactions
GROUP BY product_name, product_category
ORDER BY realized_sales DESC
LIMIT 5;
""".strip(),
        },
        "Q3 Category performance": {
            "question": "Which categories have the strongest sales and the highest return/cancellation risk?",
            "sql": """
SELECT
    product_category,
    COUNT(*) AS orders,
    ROUND(SUM(realized_sales), 2) AS realized_sales,
    ROUND(AVG(net_sales), 2) AS avg_order_value,
    ROUND(AVG(CASE WHEN order_status = 'Returned' THEN 1.0 ELSE 0.0 END) * 100, 2) AS return_rate_pct,
    ROUND(AVG(CASE WHEN order_status = 'Cancelled' THEN 1.0 ELSE 0.0 END) * 100, 2) AS cancellation_rate_pct
FROM transactions
GROUP BY product_category
ORDER BY realized_sales DESC;
""".strip(),
        },
        "Q4 Channel comparison": {
            "question": "How do Online and Offline channels compare on sales and order outcomes?",
            "sql": """
SELECT
    sales_channel,
    COUNT(*) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(realized_sales), 2) AS realized_sales,
    ROUND(AVG(net_sales), 2) AS avg_order_value,
    ROUND(AVG(CASE WHEN order_status = 'Delivered' THEN 1.0 ELSE 0.0 END) * 100, 2) AS delivery_rate_pct
FROM transactions
GROUP BY sales_channel
ORDER BY realized_sales DESC;
""".strip(),
        },
        "Q5 Payment method performance": {
            "question": "Which payment methods are used most and generate the highest revenue?",
            "sql": """
SELECT
    payment_method,
    COUNT(*) AS orders,
    ROUND(SUM(realized_sales), 2) AS realized_sales,
    ROUND(AVG(net_sales), 2) AS avg_order_value
FROM transactions
GROUP BY payment_method
ORDER BY orders DESC;
""".strip(),
        },
        "Q6 Top cities": {
            "question": "Which cities contribute the most delivered revenue?",
            "sql": """
SELECT
    city,
    COUNT(*) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(realized_sales), 2) AS realized_sales
FROM transactions
GROUP BY city
ORDER BY realized_sales DESC
LIMIT 7;
""".strip(),
        },
        "Q7 Discount bucket analysis": {
            "question": "How do discount levels relate to order count, order value, and delivered revenue?",
            "sql": """
SELECT
    discount_bucket,
    COUNT(*) AS orders,
    ROUND(AVG(net_sales), 2) AS avg_order_value,
    ROUND(SUM(realized_sales), 2) AS realized_sales
FROM transactions
GROUP BY discount_bucket
ORDER BY
    CASE discount_bucket
        WHEN '0%' THEN 1
        WHEN '1-5%' THEN 2
        WHEN '6-10%' THEN 3
        WHEN '11-15%' THEN 4
        ELSE 5
    END;
""".strip(),
        },
    }

    with sqlite3.connect(DB_PATH) as conn:
        results: dict[str, dict[str, object]] = {}
        for title, payload in queries.items():
            result_df = pd.read_sql_query(payload["sql"], conn)
            results[title] = {
                "question": payload["question"],
                "sql": payload["sql"],
                "result": result_df,
            }
        return results


def write_sql_files(sql_results: dict[str, dict[str, object]]) -> None:
    sql_chunks = []
    result_chunks = ["# Task 2 SQL Business Questions With Results\n"]

    for title, payload in sql_results.items():
        sql_chunks.append(f"-- {title}\n-- {payload['question']}\n{payload['sql']}\n")
        result = payload["result"]
        assert isinstance(result, pd.DataFrame)
        result_chunks.append(f"## {title}\n")
        result_chunks.append(f"Business question: {payload['question']}\n")
        result_chunks.append("```sql\n" + str(payload["sql"]) + "\n```\n")
        result_chunks.append(df_to_markdown(result))
        result_chunks.append("")

    SQL_FILE_PATH.write_text("\n".join(sql_chunks), encoding="utf-8")
    SQL_RESULTS_PATH.write_text("\n".join(result_chunks), encoding="utf-8")


def create_summary_tables(df: pd.DataFrame, sql_results: dict[str, dict[str, object]]) -> dict[str, pd.DataFrame]:
    monthly = (
        df.groupby("order_month")
        .agg(
            orders=("transaction_id", "count"),
            active_customers=("customer_id", "nunique"),
            booked_net_sales=("net_sales", "sum"),
            realized_sales=("realized_sales", "sum"),
            avg_order_value=("net_sales", "mean"),
        )
        .reset_index()
        .round(2)
    )

    category = (
        df.groupby("product_category")
        .agg(
            orders=("transaction_id", "count"),
            units_sold=("quantity", "sum"),
            booked_net_sales=("net_sales", "sum"),
            realized_sales=("realized_sales", "sum"),
            avg_order_value=("net_sales", "mean"),
            return_rate=("is_returned", "mean"),
            cancellation_rate=("is_cancelled", "mean"),
        )
        .reset_index()
        .sort_values("realized_sales", ascending=False)
        .round(4)
    )

    top_products = (
        df.groupby(["product_name", "product_category"])
        .agg(orders=("transaction_id", "count"), units_sold=("quantity", "sum"), realized_sales=("realized_sales", "sum"))
        .reset_index()
        .sort_values("realized_sales", ascending=False)
        .head(10)
        .round(2)
    )

    channel = (
        df.groupby("sales_channel")
        .agg(
            orders=("transaction_id", "count"),
            customers=("customer_id", "nunique"),
            realized_sales=("realized_sales", "sum"),
            avg_order_value=("net_sales", "mean"),
            delivery_rate=("is_delivered", "mean"),
        )
        .reset_index()
        .sort_values("realized_sales", ascending=False)
        .round(4)
    )

    payment = (
        df.groupby("payment_method")
        .agg(orders=("transaction_id", "count"), realized_sales=("realized_sales", "sum"), avg_order_value=("net_sales", "mean"))
        .reset_index()
        .sort_values("orders", ascending=False)
        .round(2)
    )

    status = (
        df.groupby("order_status")
        .agg(orders=("transaction_id", "count"), booked_net_sales=("net_sales", "sum"), realized_sales=("realized_sales", "sum"))
        .reset_index()
        .sort_values("orders", ascending=False)
        .round(2)
    )

    city = (
        df.groupby("city")
        .agg(orders=("transaction_id", "count"), customers=("customer_id", "nunique"), realized_sales=("realized_sales", "sum"))
        .reset_index()
        .sort_values("realized_sales", ascending=False)
        .head(10)
        .round(2)
    )

    acquisition_source = df.sort_values("order_date").copy()
    acquisition_source["first_order_month"] = acquisition_source.groupby("customer_id")["order_month"].transform("first")
    acquisition_source["is_new_customer"] = acquisition_source["first_order_month"].eq(acquisition_source["order_month"])
    acquisition = (
        acquisition_source.groupby("order_month")
        .agg(active_customers=("customer_id", "nunique"), new_customers=("is_new_customer", "sum"))
        .reset_index()
    )

    correlation_cols = ["quantity", "unit_price", "discount_pct", "gross_sales", "net_sales", "customer_age", "realized_sales"]
    correlation = df[correlation_cols].corr(numeric_only=True).round(3).reset_index().rename(columns={"index": "metric"})

    summaries = {
        "monthly_trend": monthly,
        "category_summary": category,
        "top_products": top_products,
        "channel_summary": channel,
        "payment_summary": payment,
        "status_summary": status,
        "city_summary": city,
        "customer_acquisition": acquisition,
        "correlation_matrix": correlation,
    }

    for name, table in summaries.items():
        table.to_csv(SUMMARY_DIR / f"{name}.csv", index=False)

    for title, payload in sql_results.items():
        result = payload["result"]
        assert isinstance(result, pd.DataFrame)
        result.to_csv(SUMMARY_DIR / f"{title.split()[0].lower()}_{title.split()[1].lower()}_result.csv", index=False)

    return summaries


def build_eda_report(df: pd.DataFrame, summaries: dict[str, pd.DataFrame]) -> str:
    numeric_summary = (
        df[["quantity", "unit_price", "discount_pct", "gross_sales", "net_sales", "customer_age", "realized_sales"]]
        .describe()
        .T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
        .round(2)
        .reset_index()
        .rename(columns={"index": "metric"})
    )

    category_counts = df["product_category"].value_counts().reset_index()
    category_counts.columns = ["product_category", "orders"]
    status_counts = df["order_status"].value_counts().reset_index()
    status_counts.columns = ["order_status", "orders"]

    total_orders = len(df)
    delivered_orders = int(df["is_delivered"].sum())
    returned_orders = int(df["is_returned"].sum())
    cancelled_orders = int(df["is_cancelled"].sum())
    realized_sales = float(df["realized_sales"].sum())
    booked_sales = float(df["net_sales"].sum())
    top_category = summaries["category_summary"].iloc[0]
    top_product = summaries["top_products"].iloc[0]
    best_month = summaries["monthly_trend"].sort_values("realized_sales", ascending=False).iloc[0]
    best_channel = summaries["channel_summary"].iloc[0]

    report = f"""# Task 2 EDA and Business Intelligence Report

## Objective

Task 2 focuses on exploratory data analysis, SQL-based business questions, visualization-ready summaries, and a static dashboard mock-up. This analysis uses the cleaned sales transactions dataset created in Task 1.

## Dataset Overview

- Source file: `data/cleaned_sales_transactions.csv`
- Rows analyzed: {total_orders}
- Columns analyzed: {len(df.columns)}
- Date range: {df["order_date"].min().date()} to {df["order_date"].max().date()}
- Total booked net sales: {money(booked_sales)}
- Delivered or realized sales: {money(realized_sales)}
- Delivered orders: {delivered_orders} ({pct(delivered_orders / total_orders)})
- Returned orders: {returned_orders} ({pct(returned_orders / total_orders)})
- Cancelled orders: {cancelled_orders} ({pct(cancelled_orders / total_orders)})

## Descriptive Statistics and Univariate Analysis

### Numeric Summary

{df_to_markdown(numeric_summary)}

### Product Category Distribution

{df_to_markdown(category_counts)}

### Order Status Distribution

{df_to_markdown(status_counts)}

## SQL Business Question Highlights

1. Monthly performance peaks in `{best_month["order_month"]}` with realized sales of {money(float(best_month["realized_sales"]))}.
2. The top delivered-revenue product is `{top_product["product_name"]}` with realized sales of {money(float(top_product["realized_sales"]))}.
3. The leading category is `{top_category["product_category"]}` with realized sales of {money(float(top_category["realized_sales"]))}.
4. The strongest channel is `{best_channel["sales_channel"]}` with realized sales of {money(float(best_channel["realized_sales"]))}.
5. Payment and discount summaries are available in `output/sql_query_results.md` and `output/summary_tables`.

## Multivariate Analysis and Correlation

The strongest expected relationship is between gross sales, net sales, and realized sales because revenue depends directly on quantity, unit price, and order completion status.

### Correlation Matrix

{df_to_markdown(summaries["correlation_matrix"])}

## Dashboard Mock-up Plan

The Excel dashboard focuses on:

- KPI cards for total orders, realized sales, average order value, delivery rate, return rate, and cancellation rate.
- Monthly realized sales trend.
- Category performance comparison.
- Top product ranking.
- Channel and payment method summaries.

## Business Recommendations

1. Prioritize the highest realized-revenue category and top products in campaign planning.
2. Monitor return and cancellation rates by category because they reduce realized revenue.
3. Compare online and offline performance to decide where operational improvements are needed.
4. Track monthly sales trend and customer activity as the main dashboard rhythm.
5. Use discount bucket analysis to avoid promotions that raise order volume without improving delivered revenue.
"""
    return report


def write_dashboard_json(df: pd.DataFrame, summaries: dict[str, pd.DataFrame]) -> None:
    total_orders = int(len(df))
    delivered_orders = int(df["is_delivered"].sum())
    returned_orders = int(df["is_returned"].sum())
    cancelled_orders = int(df["is_cancelled"].sum())
    realized_sales = float(df["realized_sales"].sum())
    avg_order_value = float(df["net_sales"].mean())

    dashboard_data = {
        "kpis": [
            {"metric": "Total Orders", "value": total_orders, "format": "number"},
            {"metric": "Realized Sales", "value": round(realized_sales, 2), "format": "currency"},
            {"metric": "Avg Order Value", "value": round(avg_order_value, 2), "format": "currency"},
            {"metric": "Delivery Rate", "value": round(delivered_orders / total_orders, 4), "format": "percent"},
            {"metric": "Return Rate", "value": round(returned_orders / total_orders, 4), "format": "percent"},
            {"metric": "Cancellation Rate", "value": round(cancelled_orders / total_orders, 4), "format": "percent"},
        ],
        "monthly_trend": summaries["monthly_trend"].to_dict(orient="records"),
        "category_summary": summaries["category_summary"].to_dict(orient="records"),
        "top_products": summaries["top_products"].head(5).to_dict(orient="records"),
        "channel_summary": summaries["channel_summary"].to_dict(orient="records"),
        "payment_summary": summaries["payment_summary"].to_dict(orient="records"),
        "status_summary": summaries["status_summary"].to_dict(orient="records"),
        "city_summary": summaries["city_summary"].to_dict(orient="records"),
        "cleaned_sample": df.head(25).assign(order_date=lambda x: x["order_date"].dt.strftime("%Y-%m-%d")).to_dict(orient="records"),
    }
    DASHBOARD_JSON_PATH.write_text(json.dumps(clean_json_value(dashboard_data), indent=2, default=str), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    df = load_dataset()
    save_sqlite_database(df)
    sql_results = run_sql_queries()
    write_sql_files(sql_results)
    summaries = create_summary_tables(df, sql_results)
    EDA_REPORT_PATH.write_text(build_eda_report(df, summaries), encoding="utf-8")
    write_dashboard_json(df, summaries)

    print(f"Task 2 data copied to: {LOCAL_DATA_PATH}")
    print(f"SQLite database: {DB_PATH}")
    print(f"EDA report: {EDA_REPORT_PATH}")
    print(f"SQL queries: {SQL_FILE_PATH}")
    print(f"SQL results: {SQL_RESULTS_PATH}")
    print(f"Dashboard data: {DASHBOARD_JSON_PATH}")
    print(f"Rows analyzed: {len(df)}")


if __name__ == "__main__":
    main()
