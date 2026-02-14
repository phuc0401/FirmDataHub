import mysql.connector
from datetime import datetime

from import_panel import import_panel

def create_snapshot(source_name, fiscal_year, snapshot_date, version_tag):
    conn = mysql.connector.connect(
        host="localhost", user="root", password="1234", database="vn_firm"
    )
    cursor = conn.cursor()

    # Lấy source_id từ bảng dim_data_source dựa trên source_name
    cursor.execute("SELECT source_id FROM dim_data_source WHERE source_name = %s", (source_name,))
    result = cursor.fetchone()
    if not result:
        conn.close()
        raise ValueError(f"⚠️ Không tìm thấy source_name = {source_name} trong dim_data_source")

    source_id = result[0]

    # Insert snapshot chỉ với source_id (không còn source_name)
    cursor.execute("""
        INSERT INTO fact_data_snapshot (source_id, fiscal_year, snapshot_date, version_tag, created_by, period_from, period_to)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (source_id, fiscal_year, snapshot_date, version_tag, "admin", "2021-01-01", "2021-12-31"))

    snapshot_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return snapshot_id

if __name__ == "__main__":
    # Tạo snapshot cho năm 2021
    sid = create_snapshot("vietstock", 2020, datetime.now().date(), "v2")
    print("✅ Created snapshot with ID:", sid)

    # Import dữ liệu panel vào fact tables, gắn với snapshot vừa tạo
    import_panel("d:/Project_database/GROUP_6_FirmDataHub/data/panel_2020_2024.xlsx", snapshot_id=sid)
    print("✅ Imported panel data into snapshot:", sid)




