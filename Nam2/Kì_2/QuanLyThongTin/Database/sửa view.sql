drop view v_top_buy_orders;
drop view v_top_sell_orders;


-- TOP BUY ORDER
CREATE OR REPLACE VIEW v_top_buy_orders AS
SELECT stock_id, price, SUM(quantity_remaining) AS total_quantity
FROM orders
WHERE order_type = 'BUY' AND status = 'Pending'
GROUP BY stock_id, price
ORDER BY stock_id, price DESC
LIMIT 5;

--TOP SELL ORDER
CREATE OR REPLACE VIEW v_top_sell_orders AS
SELECT stock_id, price, SUM(quantity_remaining) AS total_quantity
FROM orders
WHERE order_type = 'SELL' AND status = 'Pending'
GROUP BY stock_id, price
ORDER BY stock_id, price ASC
LIMIT 5;