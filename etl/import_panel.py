import pandas as pd
import mysql.connector
from datetime import datetime

def safe_int(value):
    """Chuyển giá trị sang int, nếu lỗi thì trả về None"""
    try:
        if pd.isna(value):
            return None
        if isinstance(value, str):
            value = value.replace(",", "").strip()
        return int(float(value))
    except (ValueError, TypeError):
        return None


def safe_float(value):
    """Chuyển giá trị sang float, giữ nguyên số âm, nếu lỗi thì trả về 0.0"""
    try:
        if isinstance(value, str):
            # bỏ dấu phẩy, khoảng trắng
            value = value.replace(",", "").strip()
            # xử lý dạng (0.05) thành -0.05
            if value.startswith("(") and value.endswith(")"):
                value = "-" + value[1:-1]
            # thay dấu trừ Unicode bằng dấu trừ chuẩn
            value = value.replace("–", "-")
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def parse_percent(value):
    """Chuyển giá trị dạng '53.4%' hoặc '-10.2%' thành số thập phân (float)."""
    if pd.isna(value):
        return 0.0
    if isinstance(value, str):
        value = value.strip().replace(",", "")
        # thay dấu trừ Unicode bằng dấu trừ chuẩn
        value = value.replace("–", "-").replace("−", "-")
        # xử lý dạng (10.2%) thành -10.2
        if value.startswith("(") and value.endswith(")"):
            value = "-" + value[1:-1]
        if value == "":
            return 0.0
        if "%" in value:
            return float(value.replace("%", "")) / 100
        return float(value)
    return float(value)
   



def import_panel(excel_path, snapshot_id):
    df = pd.read_excel(excel_path)
    # Chuẩn hóa tên cột để dễ gọi
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("/", "_")
    )

    conn = mysql.connector.connect(
        host="localhost", user="root", password="1234", database="vn_firm"
    )
    cursor = conn.cursor()

    for _, row in df.iterrows():
        stockcode = row['stockcode']
        if pd.isna(stockcode) or str(stockcode).strip() == "":
            continue

        stockcode = str(stockcode).strip().upper()

        # Check ticker exists
        cursor.execute("SELECT firm_id FROM dim_firm WHERE ticker=%s", (stockcode,))
        firm = cursor.fetchone()
        if not firm:
            print(f"⚠️ Ticker {stockcode} không có trong dim_firm, bỏ qua.")
            continue

        firm_id = firm[0]
        fiscal_year = int(row['yearend'])

        # Insert ownership data
        cursor.execute("""
            INSERT INTO fact_ownership_year (
                firm_id, fiscal_year, snapshot_id,
                foreign_own, state_own, managerial_inside_own, institutional_own, note
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                foreign_own = VALUES(foreign_own),
                state_own = VALUES(state_own),
                managerial_inside_own = VALUES(managerial_inside_own),
                institutional_own = VALUES(institutional_own),
                note = VALUES(note)
        """, (
            firm_id,
            fiscal_year,
            snapshot_id,
            parse_percent(row['foreign_ownership']),
            parse_percent(row['state_ownership']),
            parse_percent(row['managerial_inside_ownership']),
            parse_percent(row['institutional_ownership']),
            row.get('note', 'imported')
        ))

        # Insert cashflow data
        cursor.execute("""
            INSERT INTO fact_cashflow_year (
                firm_id, fiscal_year, snapshot_id,
                unit_scale, currency_code, net_cfo, capex, net_cfi
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                net_cfo = VALUES(net_cfo),
                capex = VALUES(capex),
                net_cfi = VALUES(net_cfi)
                
        """, (
            firm_id,
            fiscal_year,
            snapshot_id,
            1000000000,   # đơn vị: tỷ VND
            "VND",
            safe_float(row['net_cash_from_operating_activities']),
            safe_float(row['capital_expenditure']),
            safe_float(row['cash_flows_from_investing_activities'])
            
        ))

        # Insert financial data
        cursor.execute("""
            INSERT INTO fact_financial_year (
                firm_id, fiscal_year, snapshot_id,
                net_sales, total_assets, selling_expenses,
                general_admin_expenses, intangible_assets_net,
                manufacturing_overhead, net_operating_income,
                raw_material_consumption, merchandise_purchase_year,
                wip_goods_purchase, outside_manufacturing_expenses,
                production_cost, net_income, total_equity, total_liabilities, cash_and_equivalents,
                long_term_debt, current_assets, current_liabilities, growth_ratio, inventory, net_ppe
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON DUPLICATE KEY UPDATE
                net_sales = VALUES(net_sales),
                total_assets = VALUES(total_assets),
                selling_expenses = VALUES(selling_expenses),
                general_admin_expenses = VALUES(general_admin_expenses),
                intangible_assets_net = VALUES(intangible_assets_net),
                manufacturing_overhead = VALUES(manufacturing_overhead),
                net_operating_income = VALUES(net_operating_income),
                raw_material_consumption = VALUES(raw_material_consumption),
                merchandise_purchase_year = VALUES(merchandise_purchase_year),
                wip_goods_purchase = VALUES(wip_goods_purchase),
                outside_manufacturing_expenses = VALUES(outside_manufacturing_expenses),
                production_cost = VALUES(production_cost),
                net_income = VALUES(net_income),
                total_equity = VALUES(total_equity),
                total_liabilities = VALUES(total_liabilities),
                cash_and_equivalents = VALUES(cash_and_equivalents),
                long_term_debt = VALUES(long_term_debt),
                current_assets = VALUES(current_assets),
                current_liabilities = VALUES(current_liabilities),
                growth_ratio = VALUES(growth_ratio),
                inventory = VALUES(inventory),
                net_ppe = VALUES(net_ppe)
                
        """, (
            firm_id,
            fiscal_year,
            snapshot_id,
            safe_float(row['net_sales_revenue']),   # Excel cột "Net sales revenue"
            safe_float(row['total_assets']),
            safe_float(row['selling_expenses']),
            safe_float(row['general_and_administrative_expenditure']),
            safe_float(row['value_of_intangible_assets']),
            safe_float(row['manufacturing_overhead_(indirect_cost)']),
            safe_float(row['net_operating_income']),
            safe_float(row['consumption_of_raw_material']),
            safe_float(row['merchandise_purchase_of_the_year']),
            safe_float(row['work-in-progess_goods_purchase']),
            safe_float(row['outside_manufacturing_expenses']),
            safe_float(row['production_cost']),
            safe_float(row['net_income']),
            safe_float(row['total_shareholders_equity']),
            safe_float(row['total_liabilities']),
            safe_float(row['cash_and_cash_equivalent']),
            safe_float(row['long-term_debt']),
            safe_float(row['current_assets']),
            safe_float(row['current_liabilities']),
            parse_percent(row['growth_ratio']),
            safe_float(row['total_inventory']),
            safe_float(row['net_plant._property_and_equipment'])
            
        ))

                # Insert firm metadata (employees_count, firm_age)
        cursor.execute("""
            INSERT INTO fact_firm_year_meta (
                firm_id, fiscal_year, snapshot_id,
                employees_count, firm_age, created_at
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                employees_count = VALUES(employees_count),
                firm_age = VALUES(firm_age),
                created_at = VALUES(created_at)
        """, (
            firm_id,
            fiscal_year,
            snapshot_id,
            safe_int(row['number_of_employees']),
            safe_int(row['firm_age']),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

                # Insert innovation data (chỉ product/process innovation)
        cursor.execute("""
            INSERT INTO fact_innovation_year (
                firm_id, fiscal_year, snapshot_id,
                product_innovation, process_innovation, evidence_source_id, evidence_note, created_at
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                product_innovation = VALUES(product_innovation),
                process_innovation = VALUES(process_innovation),
                evidence_source_id = VALUES(evidence_source_id),
                evidence_note = VALUES(evidence_note),
                created_at = VALUES(created_at)
        """, (
            firm_id,
            fiscal_year,
            snapshot_id,
            safe_int(row.get('product_innovation', 0)),
            safe_int(row.get('process_innovation', 0)),
            4,
            'imported',
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

                # Insert market data
        
        shares_outstanding = safe_int(row.get('total_share_outstanding'))
        market_value_equity = safe_float(row.get('market_value_of_equity'))

        if shares_outstanding and shares_outstanding > 0:
            share_price = market_value_equity / shares_outstanding
        else:
            share_price = None
        
        dividend_cash_paid = safe_float(row.get('dividend_payment'))
        eps_basic = safe_float(row.get('eps'))
        currency_code = str(row.get('currency_code', 'VND')) if not pd.isna(row.get('currency_code')) else 'VND'
        
        cursor.execute("""
            INSERT INTO fact_market_year (
                firm_id, fiscal_year, snapshot_id,
                shares_outstanding, price_reference, share_price,
                market_value_equity, dividend_cash_paid, eps_basic,
                currency_code, created_at
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                shares_outstanding = VALUES(shares_outstanding),
                price_reference = VALUES(price_reference),
                share_price = VALUES(share_price),
                market_value_equity = VALUES(market_value_equity),
                dividend_cash_paid = VALUES(dividend_cash_paid),
                eps_basic = VALUES(eps_basic),
                currency_code = VALUES(currency_code),
                created_at = VALUES(created_at)
        """, (
            firm_id,
            fiscal_year,
            snapshot_id,
            safe_int(row.get('total_share_outstanding', None)),
            row.get('price_reference', 'close_year_end'),
            share_price,
            safe_float(row.get('market_value_of_equity', 0.0)),
            safe_float(row.get('divident_payment', 0.0)),
            safe_float(row.get('eps', 0.0)),
            row.get('currency_code', 'VND'),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))





    conn.commit()
    conn.close()

if __name__ == "__main__":
    import_panel("d:/Project_database/GROUP_6_FirmDataHub/data/panel_2020_2024.xlsx", snapshot_id=45)
