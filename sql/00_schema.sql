-- One table, one row per order. Works in SQLite and PostgreSQL.
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
    order_id         TEXT PRIMARY KEY,
    order_date       DATE          NOT NULL,
    customer_id      TEXT          NOT NULL,
    product          TEXT          NOT NULL,
    quantity         INTEGER       NOT NULL,
    unit_price       NUMERIC(10,2) NOT NULL,
    shipping_address TEXT          NOT NULL,
    payment_method   TEXT          NOT NULL,
    order_status     TEXT          NOT NULL,
    tracking_number  TEXT          NOT NULL,
    items_in_cart    INTEGER       NOT NULL,
    coupon_code      TEXT          NOT NULL,
    referral_source  TEXT          NOT NULL,
    total_price      NUMERIC(10,2) NOT NULL
);
