CREATE TABLE order_matching_log (
    log_id SERIAL PRIMARY KEY,
    order1_id INT REFERENCES orders(order_id) ON DELETE CASCADE,
    order2_id INT REFERENCES orders(order_id) ON DELETE CASCADE,
    matched_price NUMERIC(10,2) NOT NULL CHECK (matched_price > 0),
    matched_quantity INT NOT NULL CHECK (matched_quantity > 0),
    matched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
ALTER TABLE transactions ADD COLUMN quantity INT;
ALTER TABLE transactions ADD COLUMN matched_price NUMERIC(10,2);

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
BEGIN
    -- Lấy thông tin 2 lệnh
    SELECT * INTO v_order1 FROM orders WHERE order_id = NEW.order1_id;
    SELECT * INTO v_order2 FROM orders WHERE order_id = NEW.order2_id;

    v_stock_id := v_order1.stock_id;
    v_matched_price := NEW.matched_price;
    v_matched_quantity := NEW.matched_quantity;

    -- Phân biệt bên mua và bên bán
    IF v_order1.order_type = 'BUY' THEN
        v_buyer_id := v_order1.account_id;
        v_seller_id := v_order2.account_id;

        -- Cộng cổ phiếu cho người mua
        INSERT INTO portfolios (stock_id, account_id, quantity, date)
        VALUES (v_stock_id, v_buyer_id, v_matched_quantity, CURRENT_TIMESTAMP)
        ON CONFLICT (stock_id, account_id) DO UPDATE
        SET quantity = portfolios.quantity + EXCLUDED.quantity,
            date = CURRENT_TIMESTAMP;

        -- Cộng tiền cho người bán
        UPDATE accounts
        SET balance = balance + (v_matched_quantity * v_matched_price)
        WHERE account_id = v_seller_id;

        -- Hoàn tiền dư cho bên mua nếu cần
        IF v_order1.price > v_matched_price THEN
            v_price_difference := (v_order1.price - v_matched_price) * v_matched_quantity;
            UPDATE accounts
            SET balance = balance + v_price_difference
            WHERE account_id = v_buyer_id;
        END IF;

    ELSE
        -- Trường hợp order1 là SELL
        v_seller_id := v_order1.account_id;
        v_buyer_id := v_order2.account_id;

        INSERT INTO portfolios (stock_id, account_id, quantity, date)
        VALUES (v_stock_id, v_buyer_id, v_matched_quantity, CURRENT_TIMESTAMP)
        ON CONFLICT (stock_id, account_id) DO UPDATE
        SET quantity = portfolios.quantity + EXCLUDED.quantity,
            date = CURRENT_TIMESTAMP;

        UPDATE accounts
        SET balance = balance + (v_matched_quantity * v_matched_price)
        WHERE account_id = v_seller_id;

        IF v_order2.price > v_matched_price THEN
            v_price_difference := (v_order2.price - v_matched_price) * v_matched_quantity;
            UPDATE accounts
            SET balance = balance + v_price_difference
            WHERE account_id = v_buyer_id;
        END IF;
    END IF;

    -- Ghi nhận vào bảng transactions cho cả 2 lệnh
    INSERT INTO transactions (order_id, executed_at, quantity, matched_price)
    VALUES 
        (NEW.order1_id, CURRENT_TIMESTAMP, v_matched_quantity, v_matched_price),
        (NEW.order2_id, CURRENT_TIMESTAMP, v_matched_quantity, v_matched_price);

    RETURN NULL;
END;
$$ LANGUAGE plpgsql;



DROP TRIGGER IF EXISTS trg_finalize_trade ON order_matching_log;

CREATE TRIGGER trg_finalize_trade
AFTER INSERT ON order_matching_log
FOR EACH ROW
EXECUTE FUNCTION fn_finalize_trade_v2();

-- TRigger xóa portfolios khi quantity = 0
CREATE OR REPLACE FUNCTION delete_zero_quantity()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.quantity = 0 THEN
        DELETE FROM portfolios WHERE portfolios_id = NEW.portfolios_id;
        RETURN NULL; -- Bản ghi đã bị xóa nên không trả về NEW nữa
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
CREATE TRIGGER trg_delete_zero_quantity
BEFORE INSERT OR UPDATE ON portfolios
FOR EACH ROW EXECUTE FUNCTION delete_zero_quantity();






/* 
SELECT conname
FROM pg_constraint
WHERE conrelid = 'portfolios'::regclass;*/