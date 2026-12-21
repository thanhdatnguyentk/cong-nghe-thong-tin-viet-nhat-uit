
SELECT setval('companies_company_id_seq', (SELECT MAX(company_id) FROM companies));
SELECT setval('stocks_stock_id_seq', (SELECT MAX(stock_id) FROM stocks));
-- select * from companies
-- 1. Bảng log hành động của Admin
CREATE TABLE admin_user_action_log (
  log_id         SERIAL PRIMARY KEY,
  admin_user_id  INT        NOT NULL,       -- ID admin thực hiện
  action         VARCHAR(50) NOT NULL,     -- Tên hành động: e.g. 'reset_password'
  target_user_id INT        NOT NULL,       -- ID user bị tác động
  action_time    TIMESTAMPTZ DEFAULT now(), -- Thời điểm
  details        JSONB                   -- Thông tin thêm (old/new values,…)
);
-- cập nhật bảng user
ALTER TABLE users
ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT FALSE;

-- 2. Functions: lấy danh sách và tìm kiếm user
DROP FUNCTION IF EXISTS admin_function_list_users  CASCADE;
CREATE OR REPLACE FUNCTION admin_function_list_users()
RETURNS SETOF users AS $$
BEGIN
  RETURN QUERY
    SELECT * FROM users ORDER BY user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP FUNCTION IF EXISTS admin_function_search_users_by_email  CASCADE;
CREATE OR REPLACE FUNCTION admin_function_search_users_by_email(p_email TEXT)
RETURNS SETOF users AS $$
BEGIN
  RETURN QUERY
    SELECT * FROM users
     WHERE email ILIKE '%' || p_email || '%'
     ORDER BY user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP FUNCTION IF EXISTS admin_function_search_users_by_name  CASCADE;
CREATE OR REPLACE FUNCTION admin_function_search_users_by_name(p_name TEXT)
RETURNS SETOF users AS $$
BEGIN
  RETURN QUERY
    SELECT * FROM users
     WHERE first_name ILIKE '%' || p_name || '%'
        OR last_name  ILIKE '%' || p_name || '%'
     ORDER BY user_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;


-- 3. Procedures: cập nhật user
DROP PROCEDURE IF EXISTS admin_procedure_reset_password  CASCADE;
CREATE OR REPLACE PROCEDURE admin_procedure_reset_password(
  p_admin_id    INT,
  p_target_id   INT,
  p_new_password TEXT)
LANGUAGE plpgsql AS $$
BEGIN
  UPDATE users
  
     SET password = crypt(p_new_password, gen_salt('bf'))
   WHERE user_id = p_target_id;

  -- Ghi log
  INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
  VALUES (p_admin_id, 'reset_password', p_target_id,
          jsonb_build_object('new_password_hash', (SELECT password FROM users WHERE user_id = p_target_id)));
END;
$$;

DROP PROCEDURE IF EXISTS admin_procedure_update_user_info  CASCADE;
CREATE OR REPLACE PROCEDURE admin_procedure_update_user_info(
  p_admin_id   INT,
  p_target_id  INT,
  p_first_name TEXT,
  p_last_name  TEXT,
  p_email      TEXT,
  p_phone      TEXT)
LANGUAGE plpgsql AS $$
DECLARE
  _old users%ROWTYPE;
BEGIN
  SELECT * INTO _old FROM users WHERE user_id = p_target_id;

  UPDATE users
     SET first_name = p_first_name,
         last_name  = p_last_name,
         email      = p_email,
         phone      = p_phone
   WHERE user_id = p_target_id;

  -- Ghi log
  INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
  VALUES (
    p_admin_id,
    'update_user_info',
    p_target_id,
    jsonb_build_object(
      'old', row_to_json(_old),
      'new', jsonb_build_object(
        'first_name', p_first_name,
        'last_name', p_last_name,
        'email', p_email,
        'phone', p_phone
      )
    )
  );
END;
$$;

DROP PROCEDURE IF EXISTS admin_procedure_disable_user  CASCADE;
CREATE OR REPLACE PROCEDURE admin_procedure_disable_user(
  p_admin_id  INT,
  p_target_id INT)
LANGUAGE plpgsql AS $$
BEGIN
  UPDATE users
     SET is_active = FALSE
   WHERE user_id = p_target_id;

  INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id)
  VALUES (p_admin_id, 'disable_account', p_target_id, NULL);
END;
$$;

DROP PROCEDURE IF EXISTS admin_procedure_enable_user  CASCADE;
CREATE OR REPLACE PROCEDURE admin_procedure_enable_user(
  p_admin_id  INT,
  p_target_id INT)
LANGUAGE plpgsql AS $$
BEGIN
  UPDATE users
     SET is_active = TRUE
   WHERE user_id = p_target_id;

  INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id)
  VALUES (p_admin_id, 'enable_account', p_target_id, NULL);
END;
$$;


-- 4. Trigger để tự động ghi log mỗi khi user.is_active thay đổi hoặc password bị reset 
--    (trường hợp ai đó update trực tiếp bảng users)
DROP FUNCTION IF EXISTS admin_trigger_log_user_update  CASCADE;
CREATE OR REPLACE FUNCTION admin_trigger_log_user_update()
RETURNS TRIGGER AS $$
BEGIN
  IF OLD.is_active IS DISTINCT FROM NEW.is_active THEN
    INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
    VALUES (
      1001,
      CASE WHEN NEW.is_active THEN 'enable_account' ELSE 'disable_account' END,
      NEW.user_id,
      jsonb_build_object('old_active', OLD.is_active, 'new_active', NEW.is_active)
    );
  END IF;

  IF OLD.password IS DISTINCT FROM NEW.password THEN
    INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
    VALUES (
      1001,
      'reset_password_direct',
      NEW.user_id,
      jsonb_build_object('changed_at', now())
    );
  END IF;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER admin_trigger_after_user_update
AFTER UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION admin_trigger_log_user_update();


-- File: sql/admin_stock_company_management_triggers.sql
-- Quản lý cổ phiếu & công ty: trigger, function, procedure

-- 1. Functions: list và search stocks/companies
DROP FUNCTION IF EXISTS admin_function_list_stocks  CASCADE;
CREATE OR REPLACE FUNCTION admin_function_list_stocks()
RETURNS SETOF stocks AS $$
BEGIN
    RETURN QUERY
        SELECT *
          FROM stocks
         ORDER BY stock_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;
DROP FUNCTION IF EXISTS admin_function_search_stocks_by_symbol  CASCADE;
CREATE OR REPLACE FUNCTION admin_function_search_stocks_by_symbol(p_symbol TEXT)
RETURNS SETOF stocks AS $$
BEGIN
    RETURN QUERY
        SELECT *
          FROM stocks
         WHERE symbol ILIKE '%' || p_symbol || '%'
            OR name   ILIKE '%' || p_symbol || '%'
         ORDER BY stock_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP FUNCTION IF EXISTS admin_function_list_companies  CASCADE;
CREATE OR REPLACE FUNCTION admin_function_list_companies()
RETURNS SETOF companies AS $$
BEGIN
    RETURN QUERY
        SELECT *
          FROM companies
         ORDER BY company_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

DROP FUNCTION IF EXISTS admin_function_search_companies_by_name  CASCADE;
CREATE OR REPLACE FUNCTION admin_function_search_companies_by_name(p_name TEXT)
RETURNS SETOF companies AS $$
BEGIN
    RETURN QUERY
        SELECT *
          FROM companies 
         WHERE company_name ILIKE '%' || p_name || '%'
         ORDER BY company_id;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- 2. Procedures: CRUD stocks/companies

-- 2.1 Tạo mới stock	
CREATE OR REPLACE PROCEDURE admin_procedure_create_stock(
    p_admin_id      INT,
    p_symbol        TEXT,
    p_name          TEXT,
    p_company_id    INT,
    p_total_issued  BIGINT,
	p_oustanding_shares BIGINT,
    p_status        VARCHAR
)
LANGUAGE plpgsql AS $$
DECLARE
    v_stock_id INT;
BEGIN
	-- select * from stocks
    INSERT INTO stocks(symbol, company_id, total_issued, oustanding_shares, status)
    VALUES(p_symbol, p_company_id, p_total_issued, p.oustanding_shares, p_status)
    RETURNING stock_id INTO v_stock_id;

    INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
    VALUES(
        p_admin_id,
        'create_stock',
        v_stock_id,
        jsonb_build_object(
            'symbol', p_symbol,
            'name',   p_name,
            'company_id', p_company_id,
            'total_issued', p_total_issued,
            'status', p_status
        )
    );
END;
$$;

-- 2.2 Cập nhật số lượng phát hành
CREATE OR REPLACE PROCEDURE admin_procedure_update_stock_quantity(
    p_admin_id      INT,
    p_stock_id      INT,
    p_new_quantity  BIGINT
)
LANGUAGE plpgsql AS $$
DECLARE
    _old stocks%ROWTYPE;
BEGIN
    SELECT * INTO _old FROM stocks WHERE stock_id = p_stock_id;

    UPDATE stocks
       SET total_issued = p_new_quantity
     WHERE stock_id = p_stock_id;

    INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
    VALUES(
        p_admin_id,
        'update_stock_quantity',
        p_stock_id,
        jsonb_build_object(
            'old', _old.total_issued,
            'new', p_new_quantity
        )
    );
END;
$$;

-- 2.3 Cập nhật trạng thái listed/unlisted
CREATE OR REPLACE PROCEDURE admin_procedure_update_stock_status(
    p_admin_id     INT,
    p_stock_id     INT,
    p_new_status   VARCHAR
)
LANGUAGE plpgsql AS $$
DECLARE
    _old stocks%ROWTYPE;
BEGIN
    SELECT * INTO _old FROM stocks WHERE stock_id = p_stock_id;

    UPDATE stocks
       SET status     = p_new_status
     WHERE stock_id = p_stock_id;

    INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
    VALUES(
        p_admin_id,
        'update_stock_status',
        p_stock_id,
        jsonb_build_object(
            'old', _old.status,
            'new', p_new_status
        )
    );
END;
$$;
-- select * from companies
-- 2.4 Cập nhật thông tin company
CREATE OR REPLACE PROCEDURE admin_procedure_update_company_info(
    p_admin_id     INT,
    p_company_id   INT,
    p_name         TEXT,
    p_industry     TEXT,
    p_website      TEXT
)
LANGUAGE plpgsql AS $$
DECLARE
    _old companies%ROWTYPE;
BEGIN
    SELECT * INTO _old FROM companies WHERE company_id = p_company_id;

    UPDATE companies
       SET name        = p_name,
           industry    = p_industry,
           website     = p_website
     WHERE company_id = p_company_id;

    INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
    VALUES(
        p_admin_id,
        'update_company_info',
        p_company_id,
        jsonb_build_object(
            'old', row_to_json(_old),
            'new', jsonb_build_object(
                'name', p_name,
                'industry', p_industry,
                'website', p_website
            )
        )
    );
END;
$$;

-- 3. Price management: cập nhật real_time_price
CREATE OR REPLACE PROCEDURE admin_procedure_update_stock_price(
    p_admin_id   INT,
    p_stock_id   INT,
    p_price      NUMERIC
)
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO real_time_price(stock_id, price, timestamp)
    VALUES(p_stock_id, p_price, now())
    ON CONFLICT (stock_id) DO UPDATE SET
        price     = EXCLUDED.price,
        timestamp = EXCLUDED.timestamp;

    INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
    VALUES(
        p_admin_id,
        'update_stock_price',
        p_stock_id,
        jsonb_build_object('price', p_price)
    );
END;
$$;

-- 4. Triggers: log direct updates on stocks và companies
CREATE OR REPLACE FUNCTION admin_trigger_log_stock_company_update()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_TABLE_NAME = 'stocks' THEN
        IF OLD.total_issued IS DISTINCT FROM NEW.total_issued THEN
            INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
            VALUES(
                COALESCE(current_setting('app.current_admin_id')::INT, NULL),
                'update_stock_quantity',
                NEW.stock_id,
                jsonb_build_object('old', OLD.total_issued, 'new', NEW.total_issued)
            );
        END IF;
        IF OLD.status IS DISTINCT FROM NEW.status THEN
            INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
            VALUES(
                COALESCE(current_setting('app.current_admin_id')::INT, NULL),
                'update_stock_status',
                NEW.stock_id,
                jsonb_build_object('old', OLD.status, 'new', NEW.status)
            );
        END IF;
    ELSIF TG_TABLE_NAME = 'companies' THEN
        IF OLD.company_name IS DISTINCT FROM NEW.company_name OR OLD.industry IS DISTINCT FROM NEW.industry OR OLD.website IS DISTINCT FROM NEW.website THEN
            INSERT INTO admin_user_action_log(admin_user_id, action, target_user_id, details)
            VALUES(
                COALESCE(current_setting('app.current_admin_id')::INT, NULL),
                'update_company_info',
                NEW.company_id,
                jsonb_build_object(
                    'old', jsonb_build_object('company_name', OLD.company_name, 'industry', OLD.industry, 'website', OLD.website),
                    'new', jsonb_build_object('company_name', NEW.company_name, 'industry', NEW.industry, 'website', NEW.website)
                )
            );
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS admin_trigger_after_stocks_update ON stocks;
CREATE TRIGGER admin_trigger_after_stocks_update
    AFTER UPDATE ON stocks
    FOR EACH ROW EXECUTE FUNCTION admin_trigger_log_stock_company_update();

DROP TRIGGER IF EXISTS admin_trigger_after_companies_update ON companies;
CREATE TRIGGER admin_trigger_after_companies_update
    AFTER UPDATE ON companies
    FOR EACH ROW EXECUTE FUNCTION admin_trigger_log_stock_company_update();

