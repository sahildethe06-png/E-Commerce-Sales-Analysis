USE ecommerce_analytics;

-- Define merchandise revenue consistently as line-item sales from Delivered orders.
-- This excludes Cancelled, Returned, Pending, Processing and Shipped orders.

-- KPI 1: Total delivered revenue, delivered orders, units sold and AOV
WITH order_totals AS (
    SELECT
        o.order_id,
        SUM(oi.quantity * oi.unit_price) AS order_total,
        SUM(oi.quantity) AS units
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'Delivered'
    GROUP BY o.order_id
)
SELECT
    ROUND(SUM(order_total),2) AS total_delivered_revenue_inr,
    COUNT(*) AS delivered_order_count,
    SUM(units) AS units_sold,
    ROUND(AVG(order_total),2) AS average_order_value_inr
FROM order_totals;

-- KPI 2: Revenue by state
SELECT
    o.shipping_state,
    ROUND(SUM(oi.quantity * oi.unit_price),2) AS delivered_revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'Delivered'
GROUP BY o.shipping_state
ORDER BY delivered_revenue DESC;

-- KPI 3: Best-selling products by quantity
SELECT
    p.product_name,
    SUM(oi.quantity) AS units_sold
FROM products p
JOIN order_items oi ON p.product_id = oi.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'Delivered'
GROUP BY p.product_id, p.product_name
ORDER BY units_sold DESC
LIMIT 5;

-- KPI 4: Orders by status with percentage of all orders
SELECT
    order_status,
    COUNT(*) AS order_count,
    ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM orders),2) AS percentage_of_orders
FROM orders
GROUP BY order_status
ORDER BY order_count DESC;

-- KPI 5: Monthly revenue
SELECT
    DATE_FORMAT(o.order_date, '%Y-%m') AS sales_month,
    ROUND(SUM(oi.quantity * oi.unit_price),2) AS revenue
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'Delivered'
GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
ORDER BY sales_month;

-- KPI 6: Customer repeat-purchase classification
WITH customer_orders AS (
    SELECT
        c.customer_id,
        CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
        COUNT(DISTINCT o.order_id) AS delivered_orders
    FROM customers c
    LEFT JOIN orders o
        ON c.customer_id = o.customer_id
        AND o.order_status = 'Delivered'
    GROUP BY c.customer_id, customer_name
)
SELECT
    customer_name,
    delivered_orders,
    CASE
        WHEN delivered_orders = 0 THEN 'No delivered orders'
        WHEN delivered_orders = 1 THEN 'One-time customer'
        ELSE 'Repeat customer'
    END AS customer_segment
FROM customer_orders
ORDER BY delivered_orders DESC, customer_name;

-- KPI 7: Payment status overview
SELECT
    payment_status,
    COUNT(*) AS transactions,
    ROUND(SUM(amount),2) AS transaction_amount
FROM payments
GROUP BY payment_status
ORDER BY transaction_amount DESC;
