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


-- Cancel order
CREATE OR REPLACE FUNCTION fn_refund_on_cancel()
RETURNS TRIGGER AS $$
DECLARE
    refund_amount NUMERIC(15,2);
BEGIN
  -- Chỉ xử lý khi chuyển sang trạng thái Cancelled
  IF NEW.status = 'Cancelled' AND OLD.status <> 'Cancelled' THEN
    -- Nếu là BUY: hoàn lại tiền
    IF NEW.order_type = 'BUY' THEN
      refund_amount := NEW.quantity_remaining * NEW.price;
      UPDATE accounts
      SET balance = balance + refund_amount
      WHERE account_id = NEW.account_id;

    -- Nếu là SELL: hoàn lại cổ phiếu
    ELSIF NEW.order_type = 'SELL' THEN
      UPDATE portfolios
      SET quantity = quantity + NEW.quantity_remaining,
          date = CURRENT_TIMESTAMP
      WHERE account_id = NEW.account_id AND stock_id = NEW.stock_id;
    END IF;
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER trg_refund_on_cancel
AFTER UPDATE ON orders
FOR EACH ROW
WHEN (OLD.status IS DISTINCT FROM NEW.status AND NEW.status = 'Cancelled')
EXECUTE FUNCTION fn_refund_on_cancel();

