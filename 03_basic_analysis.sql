USE ecommerce_analytics;

-- 1. View all customers
SELECT * FROM customers;

-- 2. Products priced above INR 2,000
SELECT product_name, category, unit_price
FROM products
WHERE unit_price > 2000
ORDER BY unit_price DESC;

-- 3. Count customers by state
SELECT state, COUNT(*) AS customer_count
FROM customers
GROUP BY state
ORDER BY customer_count DESC;

-- 4. Product price statistics
SELECT
    COUNT(*) AS total_products,
    ROUND(AVG(unit_price),2) AS average_price,
    MIN(unit_price) AS lowest_price,
    MAX(unit_price) AS highest_price
FROM products;

-- 5. Orders by status
SELECT order_status, COUNT(*) AS total_orders
FROM orders
GROUP BY order_status
ORDER BY total_orders DESC;

-- 6. Order value (calculated from line items)
SELECT
    o.order_id,
    o.order_date,
    o.order_status,
    SUM(oi.quantity * oi.unit_price) AS order_value
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, o.order_date, o.order_status
ORDER BY o.order_date;
