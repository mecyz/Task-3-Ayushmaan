-- HAVING filters groups; percentage contribution of a category

-- name: Q15 | Customers with more than one order
SELECT customer_id,
       COUNT(*)         AS orders,
       ROUND(SUM(total_price), 2) AS gross_value
FROM orders
GROUP BY customer_id
HAVING COUNT(*) > 1
ORDER BY gross_value DESC, customer_id;

-- name: Q16 | Products whose delivered and shipped value exceeds 70000
SELECT product,
       COUNT(*)         AS orders,
       ROUND(SUM(total_price), 2) AS completed_value
FROM orders
WHERE order_status IN ('Delivered', 'Shipped')
GROUP BY product
HAVING SUM(total_price) > 70000
ORDER BY completed_value DESC, product;

-- name: Q17 | Each product's share of gross value
SELECT product,
       ROUND(SUM(total_price), 2) AS gross_value,
       ROUND(100.0 * SUM(total_price) / (SELECT SUM(total_price) FROM orders), 1) AS pct_of_total
FROM orders
GROUP BY product
ORDER BY gross_value DESC, product;

-- name: Q18 | Each status's share of orders and value
SELECT order_status,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 1) AS pct_of_orders,
       ROUND(100.0 * SUM(total_price) / (SELECT SUM(total_price) FROM orders), 1) AS pct_of_value
FROM orders
GROUP BY order_status
ORDER BY pct_of_value DESC, order_status;

-- name: Q19 | Cancelled or returned rate by product
SELECT product,
       COUNT(*) AS orders,
       SUM(CASE WHEN order_status IN ('Cancelled', 'Returned') THEN 1 ELSE 0 END) AS lost_orders,
       ROUND(100.0 * SUM(CASE WHEN order_status IN ('Cancelled', 'Returned') THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS lost_rate_pct
FROM orders
GROUP BY product
ORDER BY lost_rate_pct DESC, product;
