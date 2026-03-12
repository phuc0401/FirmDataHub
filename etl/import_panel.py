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
    """Chuyển giá trị sang float, nếu NaN trả None"""
    try:
        if pd.isna(value):
            return None

        if isinstance(value, str):
            value = value.replace(",", "").strip()

            if value.startswith("(") and value.endswith(")"):
                value = "-" + value[1:-1]

            value = value.replace("–", "-")

        return float(value)

    except (ValueError, TypeError):
        return None
def scale_money(value, scale=1000000000):
    """Chuyển tiền về đơn vị theo unit_scale"""
    v = safe_float(value)
    if v is None:
        return None
    return v / scale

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
    df = df.replace("N/A", None)
    df = df.where(pd.notnull(df), None)
    # Chuẩn hóa tên cột để dễ gọi
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("/", "_")
    )

    conn = mysql.connector.connect(
        host="localhost", user="root", password="1234", database="vn_firm_1"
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
        note = row.get('note')
        if pd.isna(note):
             note = "imported"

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
            safe_float(row['foreign_ownership']),
            safe_float(row['state_ownership']),
            safe_float(row['managerial_inside_ownership']),
            safe_float(row['institutional_ownership']),
            note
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
            scale_money(row['net_cash_from_operating_activities']),
            scale_money(row['capital_expenditure']),
            scale_money(row['cash_flows_from_investing_activities'])
            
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
            scale_money(row['net_sales_revenue']),   # Excel cột "Net sales revenue"
            scale_money(row['total_assets']),
            scale_money(row['selling_expenses']),
            scale_money(row['general_and_administrative_expenditure']),
            scale_money(row['value_of_intangible_assets']),
            scale_money(row['manufacturing_overhead_(indirect_cost)']),
            scale_money(row['net_operating_income']),
            scale_money(row['consumption_of_raw_material']),
            scale_money(row['merchandise_purchase_of_the_year']),
            scale_money(row['work-in-progess_goods_purchase']),
            scale_money(row['outside_manufacturing_expenses']),
            scale_money(row['production_cost']),
            scale_money(row['net_income']),
            scale_money(row['total_shareholders_equity']),
            scale_money(row['total_liabilities']),
            scale_money(row['cash_and_cash_equivalent']),
            scale_money(row['long-term_debt']),
            scale_money(row['current_assets']),
            scale_money(row['current_liabilities']),
            parse_percent(row['growth_ratio']),
            scale_money(row['total_inventory']),
            scale_money(row['net_plant._property_and_equipment'])
            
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

        if shares_outstanding and shares_outstanding > 0 and market_value_equity is not None:
            share_price = market_value_equity / shares_outstanding
        else:
            share_price = None
        
        dividend_cash_paid = safe_float(row.get('dividend_payment'))
        eps_basic = safe_float(row.get('eps'))
        currency_code = row.get('currency_code')
        if pd.isna(currency_code):
            currency_code = 'VND'
        else:
            currency_code = str(currency_code).strip()
    

    


        price_reference = row.get('price_reference')
        if pd.isna(price_reference) or price_reference == "":
            price_reference = "close_year_end"
        else:
             price_reference = str(price_reference)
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
            price_reference,
            share_price,
            safe_float(row.get('market_value_of_equity', 0.0)),
            safe_float(row.get('divident_payment', 0.0)),
            safe_float(row.get('eps', 0.0)),
            currency_code,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))





    conn.commit()
    conn.close()

if __name__ == "__main__":
    import_panel("d:/Project_database/GROUP_6_FirmDataHub/data/panel_2020_2024.xlsx", snapshot_id=2)
