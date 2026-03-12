import mysql.connector
from datetime import datetime

from import_panel import import_panel


def create_snapshot(source_name, fiscal_year, snapshot_date, version_tag=None):

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="vn_firm_1"
    )

    cursor = conn.cursor()

    # Lấy source_id
    cursor.execute(
        "SELECT source_id FROM dim_data_source WHERE source_name = %s",
        (source_name,)
    )

    result = cursor.fetchone()

    if not result:
        conn.close()
        raise ValueError(f"⚠️ Không tìm thấy source_name = {source_name}")

    source_id = result[0]

    # 🔹 AUTO VERSION
    if version_tag is None:

        cursor.execute("""
        SELECT MAX(CAST(SUBSTRING(version_tag,2) AS UNSIGNED))
        FROM fact_data_snapshot
        WHERE fiscal_year = %s AND source_id = %s
        """, (fiscal_year, source_id))

        last = cursor.fetchone()[0]

        if last is None:
            version_tag = "v1"
        else:
            version_tag = f"v{last + 1}"

    # 🔹 Insert snapshot
    cursor.execute("""
        INSERT INTO fact_data_snapshot
        (source_id, fiscal_year, snapshot_date, version_tag, created_by, period_from, period_to)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        source_id,
        fiscal_year,
        snapshot_date,
        version_tag,
        "admin",
        f"{fiscal_year}-01-01",
        f"{fiscal_year}-12-31"
    ))

    snapshot_id = cursor.lastrowid

    conn.commit()
    conn.close()

    print(f"✅ Snapshot created | fiscal_year={fiscal_year} | version={version_tag}")

    return snapshot_id


if __name__ == "__main__":

    sid = create_snapshot(
        "vietstock",
        2020,
        datetime.now().date(),
        None
    )

    print("✅ Snapshot ID:", sid)

    import_panel(
        "d:/Project_database/GROUP_6_FirmDataHub/data/panel_2020_2024.xlsx",
        snapshot_id=sid
    )

    print("✅ Imported panel data into snapshot:", sid)