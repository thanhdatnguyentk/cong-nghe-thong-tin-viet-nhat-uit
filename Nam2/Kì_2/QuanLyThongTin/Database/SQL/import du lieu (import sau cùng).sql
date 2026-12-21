COPY users (
    user_id, first_name, last_name, gender, birthday,
    email, phone, payment_method, password,
    is_active, created_at, updated_at
)
FROM 'C:\\DataPinance\\users.csv'
WITH (FORMAT csv, HEADER true);

delete from accounts; -- Vì có trigger tự tạo account khi tạo user nên không thể import bằng tay

COPY accounts (
    account_id, user_id, account_type, balance
)
FROM 'C:\\DataPinance\\accounts.csv'
WITH (FORMAT csv, HEADER true);


COPY companies (
    company_id, company_name, description, ticker_symbol,
    industry, listed_date, head_quarters, website
)
FROM 'C:\\DataPinance\\companies.csv'
WITH (FORMAT csv, HEADER true);

delete from stocks; -- Vì có trigger tự tạo stocks khi tạo companies nên không thể import bằng tay được

COPY stocks (
    stock_id, company_id, total_shares,
    outstanding_shares, status, issue_date
)
FROM 'C:\\DataPinance\\stocks.csv'
WITH (FORMAT csv, HEADER true);

COPY portfolios (
    portfolios_id, stock_id, account_id, date, quantity
)
FROM 'C:\\DataPinance\\portfolios.csv'
WITH (FORMAT csv, HEADER true);

COPY real_time_price (
    stock_id, timestamp, current_price
)
FROM 'C:\\DataPinance\\real_time_price_core_30_days.csv'
WITH (FORMAT csv, HEADER true);

COPY company_indicators (
    company_id, report_date, eps, pe_ratio, roe, book_value,
    market_cap, beta, revenue, net_income, total_assets, equity
)
FROM 'C:\\DataPinance\\company_indicators_sample.csv'
WITH (FORMAT csv, HEADER true);


-- AAPL (stock_id = 3, TC = 121.22)
INSERT INTO orders (account_id, stock_id, order_type, quantity, price, status) VALUES
(1001, 3, 'BUY', 300, 119.72, 'Pending'),
(1001, 3, 'BUY', 200, 120.22, 'Pending'),
(1001, 3, 'BUY', 100, 120.72, 'Pending'),
(1001, 3, 'SELL', 100, 121.72, 'Pending'),
(1001, 3, 'SELL', 200, 122.22, 'Pending'),
(1001, 3, 'SELL', 300, 122.72, 'Pending');

-- GOOG (stock_id = 5, TC = 310.77)
INSERT INTO orders (account_id, stock_id, order_type, quantity, price, status) VALUES
(1001, 5, 'BUY', 300, 309.27, 'Pending'),
(1001, 5, 'BUY', 200, 309.77, 'Pending'),
(1001, 5, 'BUY', 100, 310.27, 'Pending'),
(1001, 5, 'SELL', 100, 311.27, 'Pending'),
(1001, 5, 'SELL', 200, 311.77, 'Pending'),
(1001, 5, 'SELL', 300, 312.27, 'Pending');

-- META (stock_id = 6, TC = 151.46)
INSERT INTO orders (account_id, stock_id, order_type, quantity, price, status) VALUES
(1001, 6, 'BUY', 300, 149.96, 'Pending'),
(1001, 6, 'BUY', 200, 150.46, 'Pending'),
(1001, 6, 'BUY', 100, 150.96, 'Pending'),
(1001, 6, 'SELL', 100, 151.96, 'Pending'),
(1001, 6, 'SELL', 200, 152.46, 'Pending'),
(1001, 6, 'SELL', 300, 152.96, 'Pending');

-- MSFT (stock_id = 4, TC = 416.87)
INSERT INTO orders (account_id, stock_id, order_type, quantity, price, status) VALUES
(1001, 4, 'BUY', 300, 415.37, 'Pending'),
(1001, 4, 'BUY', 200, 415.87, 'Pending'),
(1001, 4, 'BUY', 100, 416.37, 'Pending'),
(1001, 4, 'SELL', 100, 417.37, 'Pending'),
(1001, 4, 'SELL', 200, 417.87, 'Pending'),
(1001, 4, 'SELL', 300, 418.37, 'Pending');

-- VFS (stock_id = 2, TC = 228.39)
INSERT INTO orders (account_id, stock_id, order_type, quantity, price, status) VALUES
(1001, 2, 'BUY', 300, 226.89, 'Pending'),
(1001, 2, 'BUY', 200, 227.39, 'Pending'),
(1001, 2, 'BUY', 100, 227.89, 'Pending'),
(1001, 2, 'SELL', 100, 228.89, 'Pending'),
(1001, 2, 'SELL', 200, 229.39, 'Pending'),
(1001, 2, 'SELL', 300, 229.89, 'Pending');


