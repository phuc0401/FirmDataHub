import mysql.connector
import pandas as pd

def export_panel(output_path = r"D:/Project_database/GROUP_6_FirmDataHub/outputs/panel_latest.csv"):
    conn = mysql.connector.connect(
        host="localhost", user="root", password="1234", database="vn_firm_1"
    )

    # Lấy dữ liệu từ view, chỉ chọn snapshot bạn muốn (ví dụ 46)
    query = """
    SELECT *
    FROM vw_firm_panel_latest
    WHERE snapshot_id = (SELECT MAX(snapshot_id) FROM fact_data_snapshot)
    """

    df = pd.read_sql(query, conn)


    df.to_csv(output_path, index=False)
    conn.close()
    print(f"✅ Exported panel dataset to {output_path}")
    return df

if __name__ == "__main__":
    df = export_panel()
    print(df.head())

