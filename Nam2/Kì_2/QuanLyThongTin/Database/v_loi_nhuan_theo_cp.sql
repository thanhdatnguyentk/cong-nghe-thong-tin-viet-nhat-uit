-- View: v_loi_nhuan_theo_cp
-- Mô phỏng FIFO: trừ cổ phiếu đã bán khỏi buffer, tính trung bình giá vốn còn lại

CREATE OR REPLACE VIEW v_loi_nhuan_theo_cp AS
WITH
-- Tổng các lần mua đã khớp
buy_fifo AS (
  SELECT
    o.account_id,
    o.stock_id,
    SUM(om.matched_quantity) AS total_bought,
    SUM(om.matched_quantity * om.matched_price) AS total_buy_value
  FROM order_matching_log om
  JOIN orders o ON o.order_id = om.order1_id
  WHERE o.order_type = 'BUY'
  GROUP BY o.account_id, o.stock_id
),

-- Tổng các lần bán đã khớp
sell_fifo AS (
  SELECT
    o.account_id,
    o.stock_id,
    SUM(om.matched_quantity) AS total_sold
  FROM order_matching_log om
  JOIN orders o ON o.order_id = om.order2_id
  WHERE o.order_type = 'SELL'
  GROUP BY o.account_id, o.stock_id
),

-- Số lượng còn giữ theo FIFO và giá vốn trung bình còn lại
fifo_calc AS (
  SELECT
    b.account_id,
    b.stock_id,
    (b.total_bought - COALESCE(s.total_sold, 0)) AS qty_remaining,
    CASE
      WHEN (b.total_bought - COALESCE(s.total_sold, 0)) > 0 THEN
        (b.total_buy_value
         - ((b.total_buy_value / NULLIF(b.total_bought, 0)) * COALESCE(s.total_sold, 0)))
        / NULLIF((b.total_bought - COALESCE(s.total_sold, 0)), 0)
      ELSE NULL
    END AS avg_cost_remaining
  FROM buy_fifo b
  LEFT JOIN sell_fifo s ON b.account_id = s.account_id AND b.stock_id = s.stock_id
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
)

-- Tính lãi/lỗ theo giá trị và phần trăm
SELECT
  f.account_id,
  f.stock_id,
  c.ticker_symbol,
  ROUND(lp.current_price, 2) AS current_price,
  ROUND(f.avg_cost_remaining, 2) AS gia_von_tb_con_lai,
  f.qty_remaining,
  ROUND((lp.current_price - f.avg_cost_remaining) * f.qty_remaining, 2) AS loi_nhuan_gia_tri,
  ROUND((lp.current_price - f.avg_cost_remaining) / f.avg_cost_remaining * 100, 2) AS percent_loi_nhuan
FROM fifo_calc f
JOIN latest_price lp ON lp.stock_id = f.stock_id
JOIN stocks s ON s.stock_id = f.stock_id
JOIN companies c ON c.company_id = s.company_id
WHERE f.qty_remaining > 0;



-- select * from v_loi_nhuan_theo_cp