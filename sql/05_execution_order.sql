-- Logical execution order: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY
-- The "alias trap": WHERE runs before SELECT, so it cannot use a SELECT alias.

-- WRONG (PostgreSQL: column "rev" does not exist). Left commented out on purpose.
-- SQLite accepts it as a non-standard extension, so do not rely on it.
--   SELECT total_price AS rev FROM orders WHERE rev > 3000;

-- name: Q20 | Alias trap, corrected
SELECT order_id, total_price AS rev      -- 5. SELECT creates the alias
FROM orders                              -- 1. FROM
WHERE total_price > 3000                 -- 2. WHERE uses the real column
ORDER BY rev DESC, order_id;             -- 6. ORDER BY can use the alias

-- name: Q21 | All six steps in one query
SELECT referral_source,                                  -- 5
       COUNT(*)         AS completed_orders,
       ROUND(SUM(total_price), 2) AS completed_value
FROM orders                                              -- 1
WHERE order_status IN ('Delivered', 'Shipped')           -- 2
GROUP BY referral_source                                 -- 3
HAVING COUNT(*) >= 80                                    -- 4
ORDER BY completed_value DESC, referral_source;          -- 6
