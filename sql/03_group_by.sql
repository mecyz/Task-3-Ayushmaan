-- GROUP BY with COUNT, SUM and AVG, sorted by the computed alias

-- name: Q07 | Sales by product
SELECT product,
       COUNT(*)                   AS orders,
       SUM(quantity)              AS units,
       ROUND(SUM(total_price), 2)           AS gross_value,
       ROUND(AVG(total_price), 2) AS avg_order_value
FROM orders
GROUP BY product
ORDER BY gross_value DESC, product;

-- name: Q08 | Orders by status
SELECT order_status,
       COUNT(*)                   AS orders,
       ROUND(SUM(total_price), 2)           AS gross_value,
       ROUND(AVG(total_price), 2) AS avg_order_value
FROM orders
GROUP BY order_status
ORDER BY gross_value DESC, order_status;

-- name: Q09 | Referral source performance
SELECT referral_source,
       COUNT(*)                   AS orders,
       ROUND(SUM(total_price), 2)           AS gross_value,
       ROUND(AVG(total_price), 2) AS avg_order_value
FROM orders
GROUP BY referral_source
ORDER BY gross_value DESC, referral_source;

-- name: Q10 | Payment method
SELECT payment_method,
       COUNT(*)                   AS orders,
       ROUND(SUM(total_price), 2)           AS gross_value,
       ROUND(AVG(total_price), 2) AS avg_order_value
FROM orders
GROUP BY payment_method
ORDER BY orders DESC, payment_method;

-- name: Q11 | Coupon code
SELECT coupon_code,
       COUNT(*)                   AS orders,
       ROUND(SUM(total_price), 2)           AS gross_value,
       ROUND(AVG(total_price), 2) AS avg_order_value
FROM orders
GROUP BY coupon_code
ORDER BY orders DESC, coupon_code;

-- name: Q12 | Order value by quantity
SELECT quantity,
       COUNT(*)                   AS orders,
       ROUND(SUM(total_price), 2)           AS gross_value,
       ROUND(AVG(total_price), 2) AS avg_order_value
FROM orders
GROUP BY quantity
ORDER BY quantity;

-- name: Q13 | January to June, year on year (2025 data stops in June)
SELECT SUBSTR(CAST(order_date AS TEXT), 1, 4) AS order_year,
       COUNT(*)                               AS orders,
       ROUND(SUM(total_price), 2)                       AS gross_value,
       ROUND(AVG(total_price), 2)             AS avg_order_value
FROM orders
WHERE SUBSTR(CAST(order_date AS TEXT), 6, 2) <= '06'
GROUP BY SUBSTR(CAST(order_date AS TEXT), 1, 4)
ORDER BY order_year;

-- name: Q14 | Monthly orders and value
SELECT SUBSTR(CAST(order_date AS TEXT), 1, 7) AS order_month,
       COUNT(*)                               AS orders,
       ROUND(SUM(total_price), 2)                       AS gross_value
FROM orders
GROUP BY SUBSTR(CAST(order_date AS TEXT), 1, 7)
ORDER BY order_month;
