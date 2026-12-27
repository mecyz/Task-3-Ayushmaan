-- COUNT, SUM, AVG, and how NULL changes them

-- name: Q05 | Headline figures
SELECT COUNT(*)                    AS orders,
       COUNT(DISTINCT customer_id) AS customers,
       ROUND(SUM(total_price), 2)            AS gross_value,
       ROUND(AVG(total_price), 2)  AS avg_order_value,
       ROUND(AVG(quantity), 2)     AS avg_quantity,
       MIN(total_price)            AS smallest_order,
       MAX(total_price)            AS largest_order
FROM orders;

-- name: Q06 | COUNT(*) versus COUNT(column) when values are NULL
-- NULLIF turns the 'NO_COUPON' label back into NULL for this demonstration.
SELECT COUNT(*)                                      AS all_rows,
       COUNT(NULLIF(coupon_code, 'NO_COUPON'))       AS rows_with_coupon,
       COUNT(*) - COUNT(NULLIF(coupon_code, 'NO_COUPON')) AS rows_without_coupon,
       ROUND(AVG(total_price), 2)                    AS avg_all_orders,
       ROUND(AVG(CASE WHEN coupon_code <> 'NO_COUPON'
                      THEN total_price END), 2)      AS avg_coupon_orders_only
FROM orders;
