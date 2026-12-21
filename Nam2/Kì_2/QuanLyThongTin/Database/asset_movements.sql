CREATE OR REPLACE VIEW v_asset_movements AS
SELECT
    log_id,
    created_at,
    'Cash'            AS movement_category,
    change_type       AS movement_type,
    account_id,
    NULL              AS stock_id,
    change_amount     AS amount,
    new_balance       AS new_value,
    NULL              AS change_quantity
FROM account_balance_log

UNION ALL

SELECT
    log_id,
    created_at,
    'Portfolio'       AS movement_category,
    change_type       AS movement_type,
    account_id,
    stock_id,
    NULL              AS amount,
    NULL              AS new_value,
    change_quantity   AS change_quantity
FROM portfolio_change_log

ORDER BY created_at DESC;