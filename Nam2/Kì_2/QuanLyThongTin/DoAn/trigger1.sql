-- Trigger kiểm tra điều kiện đặt lệnh trên bảng orders
-- 1. Hàm kiểm tra điều kiện đặt lệnh
CREATE OR REPLACE FUNCTION fn_check_order_condition()
RETURNS TRIGGER AS
$$
DECLARE
    v_balance NUMERIC;
    v_quantity INT;
BEGIN
    IF NEW.order_type = 'BUY' THEN
        -- Lấy số dư của tài khoản
        SELECT balance INTO v_balance
        FROM accounts
        WHERE account_id = NEW.account_id;

        IF v_balance < (NEW.price * NEW.quantity) THEN
            RAISE EXCEPTION 'Tài khoản không đủ tiền để đặt lệnh mua.';
        END IF;

    ELSIF NEW.order_type = 'SELL' THEN
        -- Kiểm tra số lượng cổ phiếu trong portfolio
        SELECT quantity INTO v_quantity
        FROM portfolios
        WHERE account_id = NEW.account_id
          AND stock_id = NEW.stock_id;

        IF NOT FOUND OR v_quantity < NEW.quantity THEN
            RAISE EXCEPTION 'Tài khoản không đủ cổ phiếu để đặt lệnh bán.';
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
-- 2. Tạo trigger cho bảng orders
DROP TRIGGER IF EXISTS tr_check_order_condition ON orders;
CREATE TRIGGER tr_check_order_condition
BEFORE INSERT
ON orders
FOR EACH ROW
EXECUTE FUNCTION fn_check_order_condition();











-- Trigger cập nhật số dư và portfolio khi lệnh được đặt và sau khi hoàn thành
ALTER TABLE orders ADD COLUMN executed_qty INT DEFAULT 0;

-- before insert
CREATE OR REPLACE FUNCTION trg_order_placement_func()
RETURNS trigger AS $$
BEGIN
    IF NEW.order_type = 'SELL' THEN
        -- Với lệnh bán: trừ số lượng cổ phiếu từ Portfolios của tài khoản đang bán.
        UPDATE portfolios
        SET quantity = quantity - NEW.quantity,
            date = CURRENT_TIMESTAMP
        WHERE account_id = NEW.account_id
          AND stock_id = NEW.stock_id;
    ELSIF NEW.order_type = 'BUY' THEN
        -- Với lệnh mua: trừ số dư (balance) của tài khoản theo tổng số tiền đặt (quantity * price)
        UPDATE accounts
        SET balance = balance - (NEW.quantity * NEW.price)
        WHERE account_id = NEW.account_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_order_placement ON orders;

CREATE TRIGGER trg_order_placement
BEFORE INSERT ON orders
FOR EACH ROW
EXECUTE PROCEDURE trg_order_placement_func();



-- After update
-- Trigger function AFTER UPDATE với debug
CREATE OR REPLACE FUNCTION trg_order_update_func()
RETURNS trigger AS $$
DECLARE
    matched_qty INT;
BEGIN
    -- Tính số lượng vừa khớp = phần giảm đi của quantity_remaining
    matched_qty := OLD.quantity_remaining - NEW.quantity_remaining;

    -- Nếu có phần khớp mới (tức quantity_remaining giảm)
    IF matched_qty > 0 THEN
        IF NEW.order_type = 'BUY' THEN
            -- Nếu BUY: cập nhật portfolios
            PERFORM 1 FROM portfolios
            WHERE account_id = NEW.account_id AND stock_id = NEW.stock_id;

            IF FOUND THEN
                UPDATE portfolios
                SET quantity = quantity + matched_qty,
                    date = CURRENT_TIMESTAMP
                WHERE account_id = NEW.account_id AND stock_id = NEW.stock_id;
            ELSE
                INSERT INTO portfolios(account_id, stock_id, quantity, date)
                VALUES (NEW.account_id, NEW.stock_id, matched_qty, CURRENT_TIMESTAMP);
            END IF;

        ELSIF NEW.order_type = 'SELL' THEN
            -- Nếu SELL: cộng tiền vào tài khoản
            UPDATE accounts
            SET balance = balance + (matched_qty * NEW.price)
            WHERE account_id = NEW.account_id;
        END IF;
    END IF;

    -- Nếu lệnh bị huỷ
    IF NEW.status = 'Cancelled' AND OLD.status <> 'Cancelled' THEN
        IF NEW.order_type = 'BUY' THEN
            -- Hoàn tiền phần chưa khớp
            UPDATE accounts
            SET balance = balance + (NEW.quantity_remaining * NEW.price)
            WHERE account_id = NEW.account_id;
        ELSIF NEW.order_type = 'SELL' THEN
            -- Trả lại cổ phiếu chưa khớp
            UPDATE portfolios
            SET quantity = quantity + NEW.quantity_remaining,
                date = CURRENT_TIMESTAMP
            WHERE account_id = NEW.account_id AND stock_id = NEW.stock_id;
        END IF;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_order_update ON orders;

CREATE TRIGGER trg_order_update
AFTER UPDATE ON orders
FOR EACH ROW
EXECUTE PROCEDURE trg_order_update_func();




-- Trigger lưu lại giá cũ khi cập nhật bảng real_time_price

CREATE TABLE IF NOT EXISTS historical_prices (
    id SERIAL PRIMARY KEY,
    stock_id INT REFERENCES stocks(stock_id) ON DELETE CASCADE,
    price DECIMAL NOT NULL,
    change_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE OR REPLACE FUNCTION fn_log_old_price()
RETURNS TRIGGER AS
$$
BEGIN
    INSERT INTO historical_prices(stock_id, price, change_timestamp)
    VALUES (OLD.stock_id, OLD.current_price, CURRENT_TIMESTAMP);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;







-- Trigger ngăn cập nhật balance âm trên bảng accounts
CREATE OR REPLACE FUNCTION fn_prevent_negative_balance()
RETURNS TRIGGER AS
$$
BEGIN
    IF NEW.balance < 0 THEN
       RAISE EXCEPTION 'Số dư tài khoản không được âm: %', NEW.balance;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS tr_prevent_negative_balance ON accounts;
CREATE TRIGGER tr_prevent_negative_balance
BEFORE UPDATE
ON accounts
FOR EACH ROW
EXECUTE FUNCTION fn_prevent_negative_balance();











-- Trigger Audit Log
-- Tạo bảng Audit log
CREATE TABLE IF NOT EXISTS audit_log (
    log_id SERIAL PRIMARY KEY,
    table_name TEXT,
    operation TEXT,
    old_data JSONB,
    new_data JSONB,
    change_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- Tạo trigger
CREATE OR REPLACE FUNCTION fn_audit_log()
RETURNS TRIGGER AS
$$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO audit_log(table_name, operation, new_data)
        VALUES (TG_RELNAME, TG_OP, to_jsonb(NEW));
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO audit_log(table_name, operation, old_data, new_data)
        VALUES (TG_RELNAME, TG_OP, to_jsonb(OLD), to_jsonb(NEW));
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO audit_log(table_name, operation, old_data)
        VALUES (TG_RELNAME, TG_OP, to_jsonb(OLD));
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS tr_audit_orders ON orders;
CREATE TRIGGER tr_audit_orders
AFTER INSERT OR UPDATE OR DELETE
ON orders
FOR EACH ROW
EXECUTE FUNCTION fn_audit_log();






-- Trigger tự động “đóng” lệnh khi đủ khớp


-- Thêm cột quantity remaining vào bảng orders 

ALTER TABLE orders
ADD COLUMN quantity_remaining INT CHECK (quantity_remaining >= 0);

-- Trigger default cho quantity_remaining

CREATE OR REPLACE FUNCTION fn_set_quantity_remaining()
RETURNS TRIGGER AS
$$
BEGIN
    -- Nếu như trường quantity_remaining không được cung cấp (NULL), 
    -- thì gán giá trị bằng quantity của lệnh.
    IF NEW.quantity_remaining IS NULL THEN
        NEW.quantity_remaining := NEW.quantity;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS tr_set_quantity_remaining ON orders;

CREATE TRIGGER tr_set_quantity_remaining
BEFORE INSERT
ON orders
FOR EACH ROW
EXECUTE FUNCTION fn_set_quantity_remaining();

-- Tạo trigger

CREATE OR REPLACE FUNCTION fn_close_filled_order()
RETURNS TRIGGER AS
$$
BEGIN
    -- Nếu số lượng chưa khớp giảm xuống bằng 0 (hoặc âm, mặc dù về lý thuyết không nên âm)
    IF NEW.quantity_remaining <= 0 AND OLD.quantity_remaining > 0 THEN
        NEW.status := 'Completed';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS tr_close_filled_order ON orders;
CREATE TRIGGER tr_close_filled_order
BEFORE UPDATE
ON orders
FOR EACH ROW
EXECUTE FUNCTION fn_close_filled_order();






--  Trigger khớp lệnh ưu tiên
CREATE OR REPLACE FUNCTION fn_match_order()
RETURNS TRIGGER AS
$$
DECLARE
    v_match RECORD;
    v_matched_qty INT;
    v_new_remaining INT;
    v_match_remaining INT;
BEGIN
    -- Nếu lệnh mới là BUY: tìm lệnh SELL đối ứng có giá <= giá mua
    IF NEW.order_type = 'BUY' THEN
        LOOP
            SELECT order_id, quantity_remaining, created_at, price
              INTO v_match
              FROM orders
             WHERE stock_id = NEW.stock_id
               AND order_type = 'SELL'
               AND status = 'Pending'
               AND price <= NEW.price
             ORDER BY price ASC, created_at ASC
             LIMIT 1;
             
            IF NOT FOUND THEN
                EXIT;  -- không có lệnh SELL phù hợp
            END IF;
            
            SELECT quantity_remaining INTO v_new_remaining FROM orders WHERE order_id = NEW.order_id;
            SELECT quantity_remaining INTO v_match_remaining FROM orders WHERE order_id = v_match.order_id;
            
            v_matched_qty := LEAST(v_new_remaining, v_match_remaining);
            
            -- Cập nhật lệnh SELL được khớp
            UPDATE orders
            SET quantity_remaining = quantity_remaining - v_matched_qty,
                status = CASE WHEN (quantity_remaining - v_matched_qty) = 0 THEN 'Completed' ELSE status END
            WHERE order_id = v_match.order_id;
            
            -- Cập nhật lệnh BUY mới
            UPDATE orders
            SET quantity_remaining = quantity_remaining - v_matched_qty,
                status = CASE WHEN (quantity_remaining - v_matched_qty) = 0 THEN 'Completed' ELSE status END
            WHERE order_id = NEW.order_id;
            
            -- Có thể chèn giao dịch (transactions) vào đây nếu cần
            
            SELECT quantity_remaining INTO v_new_remaining FROM orders WHERE order_id = NEW.order_id;
            IF v_new_remaining <= 0 THEN
                EXIT;
            END IF;
        END LOOP;
        
    -- Nếu lệnh mới là SELL: tìm lệnh BUY có giá >= giá bán
    ELSIF NEW.order_type = 'SELL' THEN
        LOOP
            SELECT order_id, quantity_remaining, created_at, price
              INTO v_match
              FROM orders
             WHERE stock_id = NEW.stock_id
               AND order_type = 'BUY'
               AND status = 'Pending'
               AND price >= NEW.price
             ORDER BY price DESC, created_at ASC
             LIMIT 1;
             
            IF NOT FOUND THEN
                EXIT;
            END IF;
            
            SELECT quantity_remaining INTO v_new_remaining FROM orders WHERE order_id = NEW.order_id;
            SELECT quantity_remaining INTO v_match_remaining FROM orders WHERE order_id = v_match.order_id;
            
            v_matched_qty := LEAST(v_new_remaining, v_match_remaining);
            
            -- Cập nhật lệnh BUY được khớp
            UPDATE orders
            SET quantity_remaining = quantity_remaining - v_matched_qty,
                status = CASE WHEN (quantity_remaining - v_matched_qty) = 0 THEN 'Completed' ELSE status END
            WHERE order_id = v_match.order_id;
            
            -- Cập nhật lệnh SELL mới
            UPDATE orders
            SET quantity_remaining = quantity_remaining - v_matched_qty,
                status = CASE WHEN (quantity_remaining - v_matched_qty) = 0 THEN 'Completed' ELSE status END
            WHERE order_id = NEW.order_id;
            
            -- (Chèn giao dịch nếu cần)
            
            SELECT quantity_remaining INTO v_new_remaining FROM orders WHERE order_id = NEW.order_id;
            IF v_new_remaining <= 0 THEN
                EXIT;
            END IF;
        END LOOP;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
DROP TRIGGER IF EXISTS tr_match_order ON orders;
CREATE TRIGGER tr_match_order
AFTER INSERT
ON orders
FOR EACH ROW
EXECUTE FUNCTION fn_match_order();


/*
select * from orders
select * from accounts
select * from portfolios

SELECT tgname
FROM pg_trigger
WHERE tgrelid = 'orders'::regclass;


DELETE FROM PORTFOLIOS
WHERE 1 = 1;
DELETE FROM ORDERS 
WHERE 1 = 1;
INSERT INTO portfolios(stock_id, account_id, date, quantity)
VALUES (1, 2, now(), 100)
INSERT INTO orders(account_id, stock_id, order_type, quantity, price)
VALUES (3, 1, 'BUY', 5, 15);

INSERT INTO orders(account_id, stock_id, order_type, quantity, price)
VALUES (2, 1, 'SELL', 5, 14);

SELECT order_id, account_id, order_type, quantity, quantity_remaining, status, created_at
FROM orders
ORDER BY order_id DESC;

SELECT account_id, balance FROM accounts ORDER BY account_id;

SELECT * FROM portfolios ORDER BY account_id, stock_id; 
*/





