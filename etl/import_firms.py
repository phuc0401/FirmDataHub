import pandas as pd
import mysql.connector

# Mapping từ chuỗi sang ID
exchange_map = {
    "HOSE": 1,
    "HNX": 2,
    "UPCOM": 3
}

industry_map = {
    "Retail": 10,
    "Insurance": 11,
    "Real Estate": 12,
    "Securities": 13,
    "Oil & Gas": 4,
    "Chemicals": 3
    # thêm các ngành khác theo bảng dim_industry_l2
}

def import_firms(excel_path):
    # Đọc file Excel
    df = pd.read_excel(excel_path)

    # Kết nối MySQL
    conn = mysql.connector.connect(
        host="localhost", user="root", password="1234", database="vn_firm"
    )
    cursor = conn.cursor()

    # Duyệt từng dòng
    for _, row in df.iterrows():
        exchange_id = exchange_map.get(row['exchange'])
        industry_id = industry_map.get(row['industry'])

        # Nếu không tìm thấy mapping thì bỏ qua hoặc báo lỗi
        if exchange_id is None or industry_id is None:
            print(f"⚠️ Không tìm thấy mapping cho {row['exchange']} hoặc {row['industry']}")
            continue

        cursor.execute("""
            INSERT INTO dim_firm (ticker, company_name, exchange_id, industry_l2_id)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE company_name=VALUES(company_name),
                                    exchange_id=VALUES(exchange_id),
                                    industry_l2_id=VALUES(industry_l2_id)
        """, (row['ticker'], row['firm_name'], exchange_id, industry_id))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    import_firms("d:/Project_database/GROUP_6_FirmDataHub/data/firm.xlsx")


