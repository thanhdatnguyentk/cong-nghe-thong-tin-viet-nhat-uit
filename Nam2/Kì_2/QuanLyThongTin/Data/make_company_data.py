import pandas as pd
import json
# Đọc file Excel
file_path = "Stock_price\price_stock.xlsx"
xls = pd.ExcelFile(file_path)

# Xem danh sách các sheet
print(xls.sheet_names)

# Đọc dữ liệu từ một sheet cụ thể, ví dụ "FPT"
df_fpt = pd.read_excel(xls, sheet_name="FPT")
print(df_fpt.head())  # Xem trước vài dòng đầu tiên
#tao bảng company co các cot: name, price, date

# company_id, company_name, description, ticker_symbol, industry, listed_date, head_quarters, website
company_data = [
    {
    "company_id": "",
    "company_name": "",
    "description": "",
    "ticker_symbol": "",
    "industry": "",
    "listed_date": "",
    "head_quarters": "",
    "website": ""
    }
]

real_time_price_data = [
    {
        "stock_id": "",
        "timestamp": "",
        "current_price": "",
        "bid_price": "",
        "ask_price": "",
        "bid_volume": "",
        "ask_volume": ""
    }
]
for idx, sheet_name in enumerate(xls.sheet_names):
    df = pd.read_excel(xls, sheet_name=sheet_name)
    # Xử lý dữ liệu nếu cần thiết
    # Ví dụ: df['Date'] = pd.to_datetime(df['Date'])
    # create table company
    # Thêm dữ liệu vào danh sách company_data
    real_time_price_data.append({
        "stock_id": idx + 1,  # Tạo ID cổ phiếu từ 1 đến n
        "timestamp": df['Date'].tolist(),
        "current_price": df['current_price'].tolist(),
        "bid_price": df['Bid'].tolist(),
        "ask_price": df['Ask'].tolist(),
        "bid_volume": df['Bid Volume'].tolist(),
        "ask_volume": df['Ask Volume'].tolist()
    })
print(company_data)
# Chuyển đổi danh sách thành DataFrame và lưu vào file Excel
df_company = pd.DataFrame(company_data)
print(df_company)
df_company.to_csv("Data/new_real_time_price.csv", index=False)