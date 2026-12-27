-- SELECT, WHERE (equality, comparison, pattern), ORDER BY

-- name: Q01 | Ten largest orders
SELECT order_id, order_date, product, quantity, total_price
FROM orders
ORDER BY total_price DESC, order_id
LIMIT 10;

-- name: Q02 | Cancelled laptop orders (equality filter)
SELECT order_id, order_date, quantity, total_price
FROM orders
WHERE product = 'Laptop' AND order_status = 'Cancelled'
ORDER BY total_price DESC, order_id;

-- name: Q03 | Orders of 3000 or more (comparison filter)
SELECT order_id, product, quantity, total_price, order_status
FROM orders
WHERE total_price >= 3000
ORDER BY total_price DESC, order_id;

-- name: Q04 | Latest 15 orders that used a SAVE coupon (pattern match)
SELECT order_id, order_date, coupon_code, total_price
FROM orders
WHERE coupon_code LIKE 'SAVE%'
ORDER BY order_date DESC, order_id
LIMIT 15;
