-- 17. UC17: Tra cứu thông tin công ty theo ticker_symbol
CREATE OR REPLACE PROCEDURE UC17_get_company_info_by_ticker(
    IN  input_ticker      VARCHAR,
    OUT p_company_id      INT,
    OUT p_company_name    VARCHAR,
    OUT p_description     TEXT,
    OUT p_ticker_symbol   VARCHAR,
    OUT p_industry        VARCHAR,
    OUT p_listed_date     TIMESTAMP,
    OUT p_head_quarters   VARCHAR,
    OUT p_website         VARCHAR
)
LANGUAGE plpgsql
AS $$
BEGIN
    SELECT 
        company_id,
        company_name,
        description,
        ticker_symbol,
        industry,
        listed_date,
        head_quarters,
        website
    INTO
        p_company_id,
        p_company_name,
        p_description,
        p_ticker_symbol,
        p_industry,
        p_listed_date,
        p_head_quarters,
        p_website
    FROM companies
    WHERE ticker_symbol = input_ticker;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Không tìm thấy công ty với mã ticker: %', input_ticker;
    END IF;
END;
$$;

-- Khai báo biến nhận kết quả
CALL UC17_get_company_info_by_ticker(
    'NOVT',       -- input_ticker
    -- OUT parameters:
    p_company_id,
    p_company_name,
    p_description,
    p_ticker_symbol,
    p_industry,
    p_listed_date,
    p_head_quarters,
    p_website
);

-- Ví dụ in ra kết quả trong khối PL/pgSQL
DO $$
DECLARE
    cid      INT;
    cname    VARCHAR;
    descr    TEXT;
    tsym     VARCHAR;
    ind      VARCHAR;
    ldate    TIMESTAMP;
    hq       VARCHAR;
    site     VARCHAR;
BEGIN
    CALL UC17_get_company_info_by_ticker(
        'FPT',
        cid, cname, descr, tsym, ind, ldate, hq, site
    );
    RAISE NOTICE 'ID: % | Name: % | Industry: % | Listed: %', cid, cname, ind, ldate;
END;
$$;

-- Tìm công ty theo tên chứa chuỗi bất kỳ (case-insensitive)
CREATE OR REPLACE FUNCTION UC_17_search_companies_by_name(
    IN input_name_pattern TEXT
)
RETURNS TABLE (
    company_id    INT,
    company_name  VARCHAR,
    ticker_symbol VARCHAR,
    industry      VARCHAR,
    listed_date   TIMESTAMP
)
LANGUAGE sql
AS $$
    SELECT
        company_id,
        company_name,
        ticker_symbol,
        industry,
        listed_date
    FROM companies
    WHERE company_name ILIKE '%' || input_name_pattern || '%';
$$;



