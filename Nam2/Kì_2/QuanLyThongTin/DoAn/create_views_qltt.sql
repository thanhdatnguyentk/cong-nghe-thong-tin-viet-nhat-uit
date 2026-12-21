
-- View: v_top_stocks
CREATE OR REPLACE VIEW v_top_stocks AS
SELECT s.stock_id, s.status, r.current_price, r.volume
FROM stocks s
JOIN real_time_price r ON s.stock_id = r.stock_id
WHERE r.volume > 100000;

-- View: v_user_accounts
CREATE OR REPLACE VIEW v_user_accounts AS
SELECT u.user_id, u.first_name, u.last_name, a.account_id, a.account_type
FROM users u
JOIN accounts a ON u.user_id = a.user_id;

-- View: v_order_status
CREATE OR REPLACE VIEW v_order_status AS
SELECT o.order_id, o.account_id, o.stock_id, o.order_type, o.quantity, o.price, o.status, o.created_at
FROM orders o
JOIN stocks s ON o.stock_id = s.stock_id
JOIN accounts a ON o.account_id = a.account_id;

-- View: v_portfolio_summary
CREATE OR REPLACE VIEW v_portfolio_summary AS
SELECT p.portfolios_id, a.account_id, s.stock_id, s.status, p.quantity, p.average_price
FROM portfolios p
JOIN stocks s ON p.stock_id = s.stock_id
JOIN accounts a ON p.account_id = a.account_id;

-- View: v_transaction_history
CREATE OR REPLACE VIEW v_transaction_history AS
SELECT t.transaction_id, t.order_id, o.account_id, t.executed_at
FROM transactions t
JOIN orders o ON t.order_id = o.order_id;

-- View: v_deposit_withdraw_log
CREATE OR REPLACE VIEW v_deposit_withdraw_log AS
SELECT d.deposit_id AS id, d.account_id, d.amount, d.deposit_time AS time, 'Deposit' AS type
FROM deposits d
UNION ALL
SELECT w.withdrawal_id AS id, w.account_id, w.amount, w.withdrawal_time AS time, 'Withdrawal' AS type
FROM withdrawals w;

-- View: v_company_listed
CREATE OR REPLACE VIEW v_company_listed AS
SELECT c.company_id, c.company_name, c.ticker_symbol, c.industry, c.listed_date
FROM companies c
JOIN stocks s ON c.company_id = s.company_id
WHERE s.status = 'Listed';

-- View: v_company_change_log
CREATE OR REPLACE VIEW v_company_change_log AS
SELECT l.log_id, l.stock_id, c.company_name, l.field_changed, l.old_value, l.new_value, l.updated_at
FROM stock_update_logs l
JOIN stocks s ON l.stock_id = s.stock_id
JOIN companies c ON s.company_id = c.company_id;

-- View: v_balance_overview
CREATE OR REPLACE VIEW v_balance_overview AS
SELECT a.account_id, a.user_id, a.account_type, a.balance,
       COALESCE(SUM(d.amount), 0) AS total_deposits,
       COALESCE(SUM(w.amount), 0) AS total_withdrawals
FROM accounts a
LEFT JOIN deposits d ON a.account_id = d.account_id
LEFT JOIN withdrawals w ON a.account_id = w.account_id
GROUP BY a.account_id, a.user_id, a.account_type, a.balance;
