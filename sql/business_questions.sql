-- Q1 Monthly revenue and order trend
-- What is the monthly order, customer, and realized revenue trend?
SELECT
    order_month,
    COUNT(*) AS orders,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(SUM(realized_sales), 2) AS realized_sales,
    ROUND(AVG(net_sales), 2) AS avg_order_value
FROM transactions
GROUP BY order_month
ORDER BY order_month;

-- Q2 Top 5 products by revenue
-- Which products produced the highest delivered revenue?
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

-- Q3 Category performance
-- Which categories have the strongest sales and the highest return/cancellation risk?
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

-- Q4 Channel comparison
-- How do Online and Offline channels compare on sales and order outcomes?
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

-- Q5 Payment method performance
-- Which payment methods are used most and generate the highest revenue?
SELECT
    payment_method,
    COUNT(*) AS orders,
    ROUND(SUM(realized_sales), 2) AS realized_sales,
    ROUND(AVG(net_sales), 2) AS avg_order_value
FROM transactions
GROUP BY payment_method
ORDER BY orders DESC;

-- Q6 Top cities
-- Which cities contribute the most delivered revenue?
SELECT
    city,
    COUNT(*) AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(SUM(realized_sales), 2) AS realized_sales
FROM transactions
GROUP BY city
ORDER BY realized_sales DESC
LIMIT 7;

-- Q7 Discount bucket analysis
-- How do discount levels relate to order count, order value, and delivered revenue?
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
