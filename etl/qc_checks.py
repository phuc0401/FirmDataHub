import pandas as pd
import os
from pathlib import Path
from import_panel import safe_int, safe_float, parse_percent

def qc_checks(excel_path, output_path="outputs/qc_report.csv"):

    BASE_DIR = Path(__file__).resolve().parent.parent
    output_path = BASE_DIR / output_path

    # tạo folder outputs nếu chưa có
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not os.path.exists(excel_path):
        raise FileNotFoundError(f"⚠️ File không tồn tại: {excel_path}")

    df = pd.read_excel(excel_path)
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("/", "_")
    )

    results = []

    for _, row in df.iterrows():
        stockcode, year = row['stockcode'], row['yearend']

        # Ownership
        foreign_own = parse_percent(row['foreign_ownership'])
        if not (0 <= foreign_own <= 1):
            results.append([stockcode, year, "foreign_ownership", "error", "Must be between 0 and 1"])
        else:
            results.append([stockcode, year, "foreign_ownership", "ok", "Valid"])

        # Shares outstanding
        shares_outstanding = safe_int(row['total_share_outstanding'])
        if shares_outstanding is None or shares_outstanding <= 0:
            results.append([stockcode, year, "total_share_outstanding", "error", "Must be > 0"])
        else:
            results.append([stockcode, year, "total_share_outstanding", "ok", "Valid"])

        # Total assets
        total_assets = safe_float(row['total_assets'])
        if total_assets is not None and total_assets < 0:
            results.append([stockcode, year, "total_assets", "error", "Must be >= 0"])
        else:
            results.append([stockcode, year, "total_assets", "ok", "Valid"])

        # Market value equity consistency
        share_price = safe_float(row.get('share_price'))
        market_value_equity = safe_float(row.get('market_value_of_equity'))

        if shares_outstanding and share_price and market_value_equity:
            calc_mve = share_price * shares_outstanding

            if abs(market_value_equity - calc_mve) > 1e6:
                results.append([
                    stockcode, year, "market_value_of_equity",
                    "error", "Does not match share_price * shares_outstanding"
                ])
            else:
                results.append([
                    stockcode, year, "market_value_of_equity",
                    "ok", "Consistent"
                ])
        else:
            results.append([
                stockcode, year, "market_value_of_equity",
                "error", "Missing data for check"
            ])

    pd.DataFrame(
        results,
        columns=["stockcode","fiscal_year","field_name","status","message"]
    ).to_csv(output_path, index=False)

    print(f"✅ QC check completed. Report saved at: {output_path}")
    print(f"Total checks: {len(results)}")

if __name__ == "__main__":
    qc_checks("d:/Project_database/GROUP_6_FirmDataHub/data/panel_2020_2024.xlsx")


