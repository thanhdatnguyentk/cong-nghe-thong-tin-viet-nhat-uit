-- loi nhuan
CREATE OR REPLACE VIEW v_total_pnl_summary AS
WITH
-- Tổng tiền & số lượng BUY đã khớp
buy_data AS (
  SELECT
    o.account_id,
    o.stock_id,
    SUM(om.matched_price * om.matched_quantity) AS total_buy_value,
    SUM(om.matched_quantity) AS total_buy_qty
  FROM order_matching_log om
  JOIN orders o ON o.order_id = om.order1_id
  WHERE o.order_type = 'BUY'
  GROUP BY o.account_id, o.stock_id
),

-- Tổng tiền & số lượng SELL đã khớp
sell_data AS (
  SELECT
    o.account_id,
    o.stock_id,
    SUM(om.matched_price * om.matched_quantity) AS total_sell_value,
    SUM(om.matched_quantity) AS total_sell_qty
  FROM order_matching_log om
  JOIN orders o ON o.order_id = om.order2_id
  WHERE o.order_type = 'SELL'
  GROUP BY o.account_id, o.stock_id
),

-- Giá hiện tại mới nhất cho mỗi cổ phiếu
latest_price AS (
  SELECT stock_id, current_price
  FROM (
    SELECT stock_id, current_price,
           ROW_NUMBER() OVER (PARTITION BY stock_id ORDER BY timestamp DESC) AS rn
    FROM real_time_price
  ) sub
  WHERE rn = 1
),

-- Gộp dữ liệu BUY + SELL + giá hiện tại
pnl_per_stock AS (
  SELECT
    COALESCE(b.account_id, s.account_id) AS account_id,
    COALESCE(b.stock_id, s.stock_id) AS stock_id,
    COALESCE(b.total_buy_value, 0) AS total_buy_value,
    COALESCE(b.total_buy_qty, 0) AS total_buy_qty,
    COALESCE(s.total_sell_value, 0) AS total_sell_value,
    COALESCE(s.total_sell_qty, 0) AS total_sell_qty,
    lp.current_price
  FROM buy_data b
  FULL OUTER JOIN sell_data s ON b.account_id = s.account_id AND b.stock_id = s.stock_id
  JOIN latest_price lp ON lp.stock_id = COALESCE(b.stock_id, s.stock_id)
),

-- Tính lãi/lỗ cho mỗi account_id
calc AS (
  SELECT
    account_id,
    SUM(
      CASE
        WHEN total_sell_qty = 0 THEN
          -- Chỉ tính unrealized
          total_buy_qty * (current_price - (total_buy_value / NULLIF(total_buy_qty, 0)))
        ELSE
          -- Tính cả realized + unrealized
          ((total_buy_qty - total_sell_qty) * (current_price - (total_buy_value / NULLIF(total_buy_qty, 0))))
          + ((total_sell_value / NULLIF(total_sell_qty, 0) - total_buy_value / NULLIF(total_buy_qty, 0)) * total_sell_qty)
      END
    ) AS loi_nhuan
  FROM pnl_per_stock
  GROUP BY account_id
)

SELECT * FROM calc;
-- drop view v_total_pnl_summary

-- sua trigger khop lenh (luu vao log)
CREATE OR REPLACE FUNCTION fn_match_order()
RETURNS TRIGGER AS
$$
DECLARE
    v_match RECORD;
    v_matched_qty INT;
    v_new_remaining INT;
    v_match_remaining INT;
    v_matched_price NUMERIC(10,2);
BEGIN
    -- Nếu lệnh mới là BUY: tìm SELL phù hợp từ người khác
    IF NEW.order_type = 'BUY' THEN
        LOOP
            SELECT order_id, quantity_remaining, created_at, price
              INTO v_match
              FROM orders
             WHERE stock_id = NEW.stock_id
               AND order_type = 'SELL'
               AND status = 'Pending'
               AND price <= NEW.price
               AND account_id != NEW.account_id
             ORDER BY price ASC, created_at ASC
             LIMIT 1;

            IF NOT FOUND THEN
                EXIT;
            END IF;

            SELECT quantity_remaining INTO v_new_remaining FROM orders WHERE order_id = NEW.order_id;
            SELECT quantity_remaining INTO v_match_remaining FROM orders WHERE order_id = v_match.order_id;

            v_matched_qty := LEAST(v_new_remaining, v_match_remaining);
            v_matched_price := v_match.price;

            UPDATE orders
            SET quantity_remaining = quantity_remaining - v_matched_qty,
                status = CASE WHEN (quantity_remaining - v_matched_qty) = 0 THEN 'Completed' ELSE status END
            WHERE order_id = v_match.order_id;

            UPDATE orders
            SET quantity_remaining = quantity_remaining - v_matched_qty,
                status = CASE WHEN (quantity_remaining - v_matched_qty) = 0 THEN 'Completed' ELSE status END
            WHERE order_id = NEW.order_id;

            -- ✅ NEW là BUY → order1 = BUY, order2 = SELL
            INSERT INTO order_matching_log (order1_id, order2_id, matched_price, matched_quantity, matched_at)
            VALUES (NEW.order_id, v_match.order_id, v_matched_price, v_matched_qty, CURRENT_TIMESTAMP);

            SELECT quantity_remaining INTO v_new_remaining FROM orders WHERE order_id = NEW.order_id;
            IF v_new_remaining <= 0 THEN
                EXIT;
            END IF;
        END LOOP;

    -- Nếu lệnh mới là SELL: tìm BUY phù hợp từ người khác
    ELSIF NEW.order_type = 'SELL' THEN
        LOOP
            SELECT order_id, quantity_remaining, created_at, price
              INTO v_match
              FROM orders
             WHERE stock_id = NEW.stock_id
               AND order_type = 'BUY'
               AND status = 'Pending'
               AND price >= NEW.price
               AND account_id != NEW.account_id
             ORDER BY price DESC, created_at ASC
             LIMIT 1;

            IF NOT FOUND THEN
                EXIT;
            END IF;

            SELECT quantity_remaining INTO v_new_remaining FROM orders WHERE order_id = NEW.order_id;
            SELECT quantity_remaining INTO v_match_remaining FROM orders WHERE order_id = v_match.order_id;

            v_matched_qty := LEAST(v_new_remaining, v_match_remaining);
            v_matched_price := v_match.price;

            UPDATE orders
            SET quantity_remaining = quantity_remaining - v_matched_qty,
                status = CASE WHEN (quantity_remaining - v_matched_qty) = 0 THEN 'Completed' ELSE status END
            WHERE order_id = v_match.order_id;

            UPDATE orders
            SET quantity_remaining = quantity_remaining - v_matched_qty,
                status = CASE WHEN (quantity_remaining - v_matched_qty) = 0 THEN 'Completed' ELSE status END
            WHERE order_id = NEW.order_id;

            -- ✅ v_match là BUY → order1 = BUY, NEW là SELL → order2
            INSERT INTO order_matching_log (order1_id, order2_id, matched_price, matched_quantity, matched_at)
            VALUES (v_match.order_id, NEW.order_id, v_matched_price, v_matched_qty, CURRENT_TIMESTAMP);

            SELECT quantity_remaining INTO v_new_remaining FROM orders WHERE order_id = NEW.order_id;
            IF v_new_remaining <= 0 THEN
                EXIT;
            END IF;
        END LOOP;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;


-- neu khong duoc thi trick lỏ
CREATE OR REPLACE VIEW v_tai_san_tong_hop AS
SELECT
  a.account_id,
  u.first_name,
  u.last_name,
  ROUND(
    a.balance + COALESCE(SUM(p.quantity * r.current_price), 0),
    2
  ) AS tai_san
FROM accounts a
JOIN users u ON u.user_id = a.user_id
LEFT JOIN portfolios p ON p.account_id = a.account_id
LEFT JOIN LATERAL (
  SELECT r1.current_price
  FROM real_time_price r1
  WHERE r1.stock_id = p.stock_id
  ORDER BY r1.timestamp DESC
  LIMIT 1
) r ON TRUE
GROUP BY a.account_id, u.first_name, u.last_name, a.balance;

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

      INSERT INTO account_balance_log (
        account_id, change_amount, new_balance, change_type, related_order_id, created_at
      )
      VALUES (
        NEW.account_id,
        refund_amount,
        (SELECT balance FROM accounts WHERE account_id = NEW.account_id),
        'ManualAdjustment',
        NEW.order_id,
        CURRENT_TIMESTAMP
      );

    -- Nếu là SELL: hoàn lại cổ phiếu
    ELSIF NEW.order_type = 'SELL' THEN
      UPDATE portfolios
      SET quantity = quantity + NEW.quantity_remaining,
          date = CURRENT_TIMESTAMP
      WHERE account_id = NEW.account_id AND stock_id = NEW.stock_id;

      INSERT INTO portfolio_change_log (
        account_id, stock_id, change_quantity, change_type, related_order_id, created_at
      )
      VALUES (
        NEW.account_id,
        NEW.stock_id,
        NEW.quantity_remaining,
        'ManualAdjustment',
        NEW.order_id,
        CURRENT_TIMESTAMP
      );
    END IF;
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;


/*
select * from v_tai_san_tong_hop order by account_id DESC;
SELECT * FROM v_total_pnl_summary
select * from v_realized_pnl_total;
select * from users;
select * from order_matching_log
select * from portfolios
select * from orders
select * from accounts order by account_id DESC;


update accounts
set balance = 1000
where account_id = 1005;


SELECT stock_id, current_price
  FROM (
    SELECT stock_id, current_price,
           ROW_NUMBER() OVER (PARTITION BY stock_id ORDER BY timestamp DESC) AS rn
    FROM real_time_price
  ) sub
  WHERE rn = 1