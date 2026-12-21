CREATE TABLE account_balance_log (
    log_id SERIAL PRIMARY KEY,
    account_id INT REFERENCES accounts(account_id) ON DELETE CASCADE,
    change_amount NUMERIC(15,2) NOT NULL,
    new_balance NUMERIC(15,2) NOT NULL,
    change_type VARCHAR(50) NOT NULL CHECK (
        change_type IN (
            'Deposit',         -- Nạp tiền
            'Withdrawal',      -- Rút tiền
            'BuyOrderPlaced',  -- Trừ tiền khi đặt lệnh mua
            'BuyRefund',       -- Hoàn tiền mua dư
            'SellExecuted',    -- Nhận tiền khi bán
            'ManualAdjustment' -- Thay đổi tay hoặc ngoại lệ
        )
    ),
    related_order_id INT REFERENCES orders(order_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE portfolios_change_log (
    log_id SERIAL PRIMARY KEY,
    account_id INT REFERENCES accounts(account_id) ON DELETE CASCADE,
    stock_id INT REFERENCES stocks(stock_id) ON DELETE CASCADE,
    change_quantity INT NOT NULL,
    new_quantity INT NOT NULL,
    change_type VARCHAR(50) NOT NULL CHECK (
        change_type IN (
            'BuyMatched',        -- Nhận cổ phiếu sau khớp lệnh mua
            'SellPlaced',        -- Trừ cổ phiếu khi đặt lệnh bán
            'ManualAdjustment'   -- Điều chỉnh tay hoặc xử lý ngoại lệ
        )
    ),
    related_order_id INT REFERENCES orders(order_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE portfolio_change_log
DROP CONSTRAINT portfolio_change_log_related_order_id_fkey;
ALTER TABLE portfolio_change_log
ADD CONSTRAINT portfolio_change_log_related_order_id_fkey
FOREIGN KEY (related_order_id) REFERENCES orders(order_id) ON DELETE SET NULL;

-- Xóa FOREIGN KEY từ account_balance_log
ALTER TABLE account_balance_log
DROP CONSTRAINT IF EXISTS account_balance_log_related_order_id_fkey;

-- Xóa FOREIGN KEY từ portfolio_change_log
ALTER TABLE portfolio_change_log
DROP CONSTRAINT IF EXISTS portfolio_change_log_related_order_id_fkey;

ALTER TABLE account_balance_log
ALTER COLUMN related_order_id DROP NOT NULL;

ALTER TABLE portfolio_change_log
ALTER COLUMN related_order_id DROP NOT NULL;

CREATE OR REPLACE FUNCTION fn_finalize_trade_v2()
RETURNS TRIGGER AS
$$
DECLARE
    v_order1 RECORD;
    v_order2 RECORD;
    v_buyer_id INT;
    v_seller_id INT;
    v_stock_id INT;
    v_matched_price NUMERIC(10,2);
    v_matched_quantity INT;
    v_price_difference NUMERIC(10,2);
    v_new_balance NUMERIC(15,2);
    v_new_quantity INT;
BEGIN
    -- Lấy thông tin 2 lệnh
    SELECT * INTO v_order1 FROM orders WHERE order_id = NEW.order1_id;
    SELECT * INTO v_order2 FROM orders WHERE order_id = NEW.order2_id;

    v_stock_id := v_order1.stock_id;
    v_matched_price := NEW.matched_price;
    v_matched_quantity := NEW.matched_quantity;

    -- Phân biệt bên mua và bán
    IF v_order1.order_type = 'BUY' THEN
        v_buyer_id := v_order1.account_id;
        v_seller_id := v_order2.account_id;

        -- Cộng cổ phiếu cho người mua
        INSERT INTO portfolios (stock_id, account_id, quantity, date)
        VALUES (v_stock_id, v_buyer_id, v_matched_quantity, CURRENT_TIMESTAMP)
        ON CONFLICT (stock_id, account_id) DO UPDATE
        SET quantity = portfolios.quantity + EXCLUDED.quantity,
            date = CURRENT_TIMESTAMP;

        -- Lấy số lượng mới để ghi log
        SELECT quantity INTO v_new_quantity
        FROM portfolios
        WHERE stock_id = v_stock_id AND account_id = v_buyer_id;

        -- Ghi log danh mục
        INSERT INTO portfolio_change_log (
            account_id, stock_id, change_quantity, new_quantity,
            change_type, related_order_id, created_at
        )
        VALUES (
            v_buyer_id, v_stock_id, v_matched_quantity, v_new_quantity,
            'BuyMatched', NEW.order1_id, CURRENT_TIMESTAMP
        );

        -- Cộng tiền cho người bán
        UPDATE accounts
        SET balance = balance + (v_matched_quantity * v_matched_price)
        WHERE account_id = v_seller_id;

        SELECT balance INTO v_new_balance FROM accounts WHERE account_id = v_seller_id;

        INSERT INTO account_balance_log (
            account_id, change_amount, new_balance,
            change_type, related_order_id, created_at
        )
        VALUES (
            v_seller_id, v_matched_quantity * v_matched_price, v_new_balance,
            'SellExecuted', NEW.order2_id, CURRENT_TIMESTAMP
        );

        -- Hoàn tiền dư nếu cần
        IF v_order1.price > v_matched_price THEN
            v_price_difference := (v_order1.price - v_matched_price) * v_matched_quantity;

            UPDATE accounts
            SET balance = balance + v_price_difference
            WHERE account_id = v_buyer_id;

            SELECT balance INTO v_new_balance FROM accounts WHERE account_id = v_buyer_id;

            INSERT INTO account_balance_log (
                account_id, change_amount, new_balance,
                change_type, related_order_id, created_at
            )
            VALUES (
                v_buyer_id, v_price_difference, v_new_balance,
                'BuyRefund', NEW.order1_id, CURRENT_TIMESTAMP
            );
        END IF;

    ELSE
        -- Trường hợp order1 là SELL
        v_seller_id := v_order1.account_id;
        v_buyer_id := v_order2.account_id;

        -- Cộng cổ phiếu cho người mua
        INSERT INTO portfolios (stock_id, account_id, quantity, date)
        VALUES (v_stock_id, v_buyer_id, v_matched_quantity, CURRENT_TIMESTAMP)
        ON CONFLICT (stock_id, account_id) DO UPDATE
        SET quantity = portfolios.quantity + EXCLUDED.quantity,
            date = CURRENT_TIMESTAMP;

        SELECT quantity INTO v_new_quantity
        FROM portfolios
        WHERE stock_id = v_stock_id AND account_id = v_buyer_id;

        INSERT INTO portfolio_change_log (
            account_id, stock_id, change_quantity, new_quantity,
            change_type, related_order_id, created_at
        )
        VALUES (
            v_buyer_id, v_stock_id, v_matched_quantity, v_new_quantity,
            'BuyMatched', NEW.order2_id, CURRENT_TIMESTAMP
        );

        -- Cộng tiền cho người bán
        UPDATE accounts
        SET balance = balance + (v_matched_quantity * v_matched_price)
        WHERE account_id = v_seller_id;

        SELECT balance INTO v_new_balance FROM accounts WHERE account_id = v_seller_id;

        INSERT INTO account_balance_log (
            account_id, change_amount, new_balance,
            change_type, related_order_id, created_at
        )
        VALUES (
            v_seller_id, v_matched_quantity * v_matched_price, v_new_balance,
            'SellExecuted', NEW.order1_id, CURRENT_TIMESTAMP
        );

        -- Hoàn tiền nếu BUY đặt giá cao hơn
        IF v_order2.price > v_matched_price THEN
            v_price_difference := (v_order2.price - v_matched_price) * v_matched_quantity;

            UPDATE accounts
            SET balance = balance + v_price_difference
            WHERE account_id = v_buyer_id;

            SELECT balance INTO v_new_balance FROM accounts WHERE account_id = v_buyer_id;

            INSERT INTO account_balance_log (
                account_id, change_amount, new_balance,
                change_type, related_order_id, created_at
            )
            VALUES (
                v_buyer_id, v_price_difference, v_new_balance,
                'BuyRefund', NEW.order2_id, CURRENT_TIMESTAMP
            );
        END IF;
    END IF;

    -- Ghi giao dịch cho cả 2 lệnh
    INSERT INTO transactions (order_id, executed_at, quantity, matched_price)
    VALUES 
        (NEW.order1_id, CURRENT_TIMESTAMP, v_matched_quantity, v_matched_price),
        (NEW.order2_id, CURRENT_TIMESTAMP, v_matched_quantity, v_matched_price);

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION UC3_process_withdrawal()
RETURNS TRIGGER AS $$
DECLARE
    current_balance NUMERIC(15,2);
    new_balance NUMERIC(15,2);
BEGIN
    -- Lấy số dư hiện tại
    SELECT balance INTO current_balance
    FROM accounts
    WHERE account_id = NEW.account_id;

    -- Kiểm tra đủ tiền không
    IF NEW.amount > current_balance THEN
        RAISE EXCEPTION 'Số dư không đủ để rút tiền';
    END IF;

    -- Cập nhật số dư
    UPDATE accounts
    SET balance = balance - NEW.amount
    WHERE account_id = NEW.account_id;

    -- Lấy số dư mới
    SELECT balance INTO new_balance
    FROM accounts
    WHERE account_id = NEW.account_id;

    -- Ghi log
    INSERT INTO account_balance_log (
        account_id,
        change_amount,
        new_balance,
        change_type,
        related_order_id,
        created_at
    )
    VALUES (
        NEW.account_id,
        -NEW.amount,         -- âm vì là rút
        new_balance,
        'Withdrawal',
        NULL,
        CURRENT_TIMESTAMP
    );

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION UC2_update_balance_after_deposit()
RETURNS TRIGGER AS $$
DECLARE
    v_new_balance NUMERIC(15,2);
BEGIN
    -- Cập nhật số dư
    UPDATE accounts
    SET balance = balance + NEW.amount
    WHERE account_id = NEW.account_id;

    -- Lấy lại số dư mới sau cập nhật
    SELECT balance INTO v_new_balance
    FROM accounts
    WHERE account_id = NEW.account_id;

    -- Ghi vào bảng log
    INSERT INTO account_balance_log (
        account_id,
        change_amount,
        new_balance,
        change_type,
        related_order_id,
        created_at
    )
    VALUES (
        NEW.account_id,
        NEW.amount,
        v_new_balance,
        'Deposit',
        NULL,
        CURRENT_TIMESTAMP
    );

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION trg_order_placement_func()
RETURNS trigger AS $$
DECLARE
    v_new_quantity INT;
    v_new_balance NUMERIC(15,2);
BEGIN
    IF NEW.order_type = 'SELL' THEN
        -- Trừ cổ phiếu khi đặt lệnh bán
        UPDATE portfolios
        SET quantity = quantity - NEW.quantity,
            date = CURRENT_TIMESTAMP
        WHERE account_id = NEW.account_id
          AND stock_id = NEW.stock_id;

        -- Lấy lại số lượng mới sau khi trừ
        SELECT quantity INTO v_new_quantity
        FROM portfolios
        WHERE account_id = NEW.account_id AND stock_id = NEW.stock_id;

        -- Ghi log trừ cổ phiếu
        INSERT INTO portfolio_change_log (
            account_id, stock_id, change_quantity, new_quantity,
            change_type, related_order_id, created_at
        )
        VALUES (
            NEW.account_id, NEW.stock_id, -NEW.quantity, v_new_quantity,
            'SellPlaced', NEW.order_id, CURRENT_TIMESTAMP
        );

    ELSIF NEW.order_type = 'BUY' THEN
        -- Trừ tiền khi đặt lệnh mua
        UPDATE accounts
        SET balance = balance - (NEW.quantity * NEW.price)
        WHERE account_id = NEW.account_id;

        -- Lấy lại số dư mới sau khi trừ
        SELECT balance INTO v_new_balance
        FROM accounts
        WHERE account_id = NEW.account_id;

        -- Ghi log trừ tiền
        INSERT INTO account_balance_log (
            account_id, change_amount, new_balance,
            change_type, related_order_id, created_at
        )
        VALUES (
            NEW.account_id, -(NEW.quantity * NEW.price), v_new_balance,
            'BuyOrderPlaced', NEW.order_id, CURRENT_TIMESTAMP
        );
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;


