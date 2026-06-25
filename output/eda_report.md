# Task 2 EDA and Business Intelligence Report

## Objective

Task 2 focuses on exploratory data analysis, SQL-based business questions, visualization-ready summaries, and a static dashboard mock-up. This analysis uses the cleaned sales transactions dataset created in Task 1.

## Dataset Overview

- Source file: `data/cleaned_sales_transactions.csv`
- Rows analyzed: 138
- Columns analyzed: 26
- Date range: 2025-01-01 to 2025-06-30
- Total booked net sales: 630,195.86
- Delivered or realized sales: 320,834.34
- Delivered orders: 60 (43.5%)
- Returned orders: 39 (28.3%)
- Cancelled orders: 39 (28.3%)

## Descriptive Statistics and Univariate Analysis

### Numeric Summary

| metric         | count  | mean    | std     | min   | 25%    | 50%     | 75%     | max      |
| -------------- | ------ | ------- | ------- | ----- | ------ | ------- | ------- | -------- |
| quantity       | 138.00 | 2.96    | 2.80    | 1.00  | 1.25   | 3.00    | 4.00    | 20.00    |
| unit_price     | 138.00 | 1811.26 | 2376.40 | 0.15  | 295.83 | 837.68  | 2375.70 | 9177.21  |
| discount_pct   | 138.00 | 0.08    | 0.08    | 0.00  | 0.00   | 0.10    | 0.10    | 0.50     |
| gross_sales    | 138.00 | 4938.18 | 7283.79 | 0.30  | 829.15 | 2133.18 | 6974.59 | 36708.84 |
| net_sales      | 138.00 | 4566.64 | 6799.69 | 0.27  | 740.14 | 1938.02 | 6413.61 | 34712.16 |
| customer_age   | 133.00 | 29.14   | 4.12    | 24.00 | 25.00  | 28.00   | 32.00   | 36.00    |
| realized_sales | 138.00 | 2324.89 | 5742.90 | 0.00  | 0.00   | 0.00    | 1836.37 | 34712.16 |

### Product Category Distribution

| product_category | orders |
| ---------------- | ------ |
| Stationery       | 36     |
| Sports           | 35     |
| Home & Kitchen   | 34     |
| Electronics      | 33     |

### Order Status Distribution

| order_status | orders |
| ------------ | ------ |
| Delivered    | 60     |
| Returned     | 39     |
| Cancelled    | 39     |

## SQL Business Question Highlights

1. Monthly performance peaks in `2025-02` with realized sales of 95,133.33.
2. The top delivered-revenue product is `Air Fryer` with realized sales of 155,665.06.
3. The leading category is `Home & Kitchen` with realized sales of 181,891.18.
4. The strongest channel is `Offline` with realized sales of 171,277.24.
5. Payment and discount summaries are available in `output/sql_query_results.md` and `output/summary_tables`.

## Multivariate Analysis and Correlation

The strongest expected relationship is between gross sales, net sales, and realized sales because revenue depends directly on quantity, unit price, and order completion status.

### Correlation Matrix

| metric         | quantity | unit_price | discount_pct | gross_sales | net_sales | customer_age | realized_sales |
| -------------- | -------- | ---------- | ------------ | ----------- | --------- | ------------ | -------------- |
| quantity       | 1.00     | -0.07      | -0.04        | 0.24        | 0.24      | -0.07        | 0.27           |
| unit_price     | -0.07    | 1.00       | 0.01         | 0.84        | 0.84      | 0.01         | 0.56           |
| discount_pct   | -0.04    | 0.01       | 1.00         | -0.01       | -0.07     | 0.04         | -0.04          |
| gross_sales    | 0.24     | 0.84       | -0.01        | 1.00        | 1.00      | 0.00         | 0.70           |
| net_sales      | 0.24     | 0.84       | -0.07        | 1.00        | 1.00      | -0.00        | 0.71           |
| customer_age   | -0.07    | 0.01       | 0.04         | 0.00        | -0.00     | 1.00         | 0.01           |
| realized_sales | 0.27     | 0.56       | -0.04        | 0.70        | 0.71      | 0.01         | 1.00           |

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
