# Task 2 SQL Business Questions With Results

## Q1 Monthly revenue and order trend

Business question: What is the monthly order, customer, and realized revenue trend?

```sql
SELECT
    order_month,
    COUNT(*) AS orders,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(SUM(realized_sales), 2) AS realized_sales,
    ROUND(AVG(net_sales), 2) AS avg_order_value
FROM transactions
GROUP BY order_month
ORDER BY order_month;
```

| order_month | orders | active_customers | realized_sales | avg_order_value |
| ----------- | ------ | ---------------- | -------------- | --------------- |
| 2025-01     | 34     | 10               | 44390.75       | 3159.56         |
| 2025-02     | 22     | 12               | 95133.33       | 7132.56         |
| 2025-03     | 18     | 8                | 58867.97       | 5366.68         |
| 2025-04     | 15     | 10               | 26014.85       | 5119.38         |
| 2025-05     | 20     | 11               | 36406.88       | 4036.21         |
| 2025-06     | 29     | 10               | 60020.56       | 3853.08         |

## Q2 Top 5 products by revenue

Business question: Which products produced the highest delivered revenue?

```sql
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
```

| product_name      | product_category | orders | units_sold | realized_sales |
| ----------------- | ---------------- | ------ | ---------- | -------------- |
| Air Fryer         | Home & Kitchen   | 12     | 31         | 155665.06      |
| Cricket Bat       | Sports           | 10     | 25         | 30126.09       |
| Running Shoes     | Sports           | 13     | 34         | 26780.20       |
| Bluetooth Speaker | Electronics      | 11     | 33         | 24400.58       |
| Yoga Mat          | Sports           | 12     | 50         | 23225.72       |

## Q3 Category performance

Business question: Which categories have the strongest sales and the highest return/cancellation risk?

```sql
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
```

| product_category | orders | realized_sales | avg_order_value | return_rate_pct | cancellation_rate_pct |
| ---------------- | ------ | -------------- | --------------- | --------------- | --------------------- |
| Home & Kitchen   | 34     | 181891.18      | 8790.85         | 23.53           | 23.53                 |
| Sports           | 35     | 80132.01       | 5251.97         | 31.43           | 20.00                 |
| Electronics      | 33     | 41448.25       | 3504.97         | 24.24           | 39.39                 |
| Stationery       | 36     | 17362.90       | 884.00          | 33.33           | 30.56                 |

## Q4 Channel comparison

Business question: How do Online and Offline channels compare on sales and order outcomes?

```sql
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
```

| sales_channel | orders | customers | realized_sales | avg_order_value | delivery_rate_pct |
| ------------- | ------ | --------- | -------------- | --------------- | ----------------- |
| Offline       | 84     | 12        | 171277.24      | 4441.11         | 41.67             |
| Online        | 54     | 13        | 149557.10      | 4761.91         | 46.30             |

## Q5 Payment method performance

Business question: Which payment methods are used most and generate the highest revenue?

```sql
SELECT
    payment_method,
    COUNT(*) AS orders,
    ROUND(SUM(realized_sales), 2) AS realized_sales,
    ROUND(AVG(net_sales), 2) AS avg_order_value
FROM transactions
GROUP BY payment_method
ORDER BY orders DESC;
```

| payment_method | orders | realized_sales | avg_order_value |
| -------------- | ------ | -------------- | --------------- |
| Card           | 51     | 135795.78      | 3919.83         |
| UPI            | 33     | 49281.06       | 4203.98         |
| Net Banking    | 33     | 46309.99       | 4186.51         |
| Cash           | 21     | 89447.51       | 7304.67         |

## Q6 Top cities

Business question: Which cities contribute the most delivered revenue?

```sql
SELECT
    city,
    COUNT(*) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(realized_sales), 2) AS realized_sales
FROM transactions
GROUP BY city
ORDER BY realized_sales DESC
LIMIT 7;
```

| city       | orders | customers | realized_sales |
| ---------- | ------ | --------- | -------------- |
| Pune       | 13     | 2         | 52991.10       |
| Chandigarh | 16     | 1         | 48429.31       |
| Kolkata    | 13     | 2         | 41378.39       |
| Kochi      | 13     | 2         | 40661.43       |
| Ahmedabad  | 15     | 1         | 34183.59       |
| Delhi      | 13     | 1         | 28011.65       |
| Hyderabad  | 13     | 2         | 25439.98       |

## Q7 Discount bucket analysis

Business question: How do discount levels relate to order count, order value, and delivered revenue?

```sql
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
```

| discount_bucket | orders | avg_order_value | realized_sales |
| --------------- | ------ | --------------- | -------------- |
| 0%              | 42     | 4733.27         | 119373.16      |
| 1-5%            | 26     | 4449.02         | 35050.91       |
| 6-10%           | 45     | 5617.68         | 133681.68      |
| 11-15%          | 22     | 2529.67         | 26720.20       |
| 16-50%          | 3      | 2425.30         | 6008.39        |
