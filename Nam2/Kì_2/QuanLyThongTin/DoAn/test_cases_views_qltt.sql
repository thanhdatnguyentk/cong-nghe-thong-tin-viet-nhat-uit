
-- =========================================
-- TEST CASES KIỂM TRA VIEW HỆ THỐNG CHỨNG KHOÁN
-- =========================================

-- View: v_top_stocks
-- ✅ Hiển thị cổ phiếu có volume > 100000
SELECT * FROM v_top_stocks;
-- ✅ Kiểm tra cột stock_id và current_price tồn tại
SELECT stock_id, current_price FROM v_top_stocks LIMIT 5;
-- ✅ Không có dòng nào với volume <= 100000
SELECT * FROM v_top_stocks WHERE volume <= 100000;

-- View: v_user_accounts
-- ✅ Xem thông tin người dùng và tài khoản
SELECT * FROM v_user_accounts;
-- ✅ Kiểm tra có đúng cặp user_id – account_id
SELECT user_id, account_id FROM v_user_accounts;
-- ✅ Kiểm tra không có NULL trong account_type
SELECT * FROM v_user_accounts WHERE account_type IS NULL;

-- View: v_order_status
-- ✅ Xem tất cả lệnh đã đặt
SELECT * FROM v_order_status;
-- ✅ Kiểm tra các trạng thái hợp lệ
SELECT DISTINCT status FROM v_order_status;
-- ✅ Kiểm tra thông tin giá và số lượng hợp lệ
SELECT * FROM v_order_status WHERE price <= 0 OR quantity <= 0;

-- View: v_portfolio_summary
-- ✅ Xem toàn bộ danh mục đầu tư
SELECT * FROM v_portfolio_summary;
-- ✅ Kiểm tra giá trung bình không âm
SELECT * FROM v_portfolio_summary WHERE average_price < 0;
-- ✅ Kiểm tra số lượng cổ phiếu > 0
SELECT * FROM v_portfolio_summary WHERE quantity <= 0;

-- View: v_transaction_history
-- ✅ Xem lịch sử khớp lệnh
SELECT * FROM v_transaction_history;
-- ✅ Kiểm tra có order_id hợp lệ
SELECT * FROM v_transaction_history WHERE order_id IS NULL;
-- ✅ Kiểm tra thời gian khớp lệnh không null
SELECT * FROM v_transaction_history WHERE executed_at IS NULL;

-- View: v_deposit_withdraw_log
-- ✅ Xem tất cả giao dịch nạp/rút
SELECT * FROM v_deposit_withdraw_log ORDER BY time DESC;
-- ✅ Phân biệt đúng loại giao dịch
SELECT DISTINCT type FROM v_deposit_withdraw_log;
-- ✅ Kiểm tra số tiền giao dịch dương
SELECT * FROM v_deposit_withdraw_log WHERE amount <= 0;

-- View: v_company_listed
-- ✅ Hiển thị công ty đang niêm yết
SELECT * FROM v_company_listed;
-- ✅ Kiểm tra trạng thái cổ phiếu = 'Listed'
-- (view này đã lọc từ bảng)
-- ✅ Kiểm tra ngành nghề hiển thị
SELECT DISTINCT industry FROM v_company_listed;

-- View: v_company_change_log
-- ✅ Xem log thay đổi thông tin công ty
SELECT * FROM v_company_change_log;
-- ✅ Kiểm tra có trường thay đổi nào bất thường
SELECT * FROM v_company_change_log WHERE field_changed IS NULL;
-- ✅ Kiểm tra thời gian cập nhật không null
SELECT * FROM v_company_change_log WHERE updated_at IS NULL;

-- View: v_balance_overview
-- ✅ Xem tổng quan số dư người dùng
SELECT * FROM v_balance_overview;
-- ✅ Kiểm tra dữ liệu tổng hợp đúng định dạng
SELECT account_id, total_deposits, total_withdrawals FROM v_balance_overview;
-- ✅ Kiểm tra giá trị âm bất thường
SELECT * FROM v_balance_overview WHERE balance < 0;
