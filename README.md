# 📊 Firm Data Hub

A centralized system for storing, validating, versioning, and exporting firm-level panel data of Vietnamese listed companies (2020–2024).

> **Developed as part of the Database & Data Processing course.**

---

## 📌 Overview

The Firm Data Hub is designed to manage structured panel data for 20 selected firms across 5 fiscal years (2020–2024).  
It supports **38 variables** covering ownership, market, financial statements, cashflow, innovation, and metadata.

**The system implements:**
* DIM–FACT–SNAPSHOT schema in MySQL
* Per-year firm-level data import
* Snapshot versioning for updates
* Quality control (QC) checks
* Export of clean datasets for analysis

---

## 🚀 Features

* 🗂️ **Firm catalog management** (ticker, name, exchange, industry)  
* 📥 **Import panel data** (38 variables × 10 tickers × 5 years)  
* 🔄 **Snapshot/versioning** with source tracking  
* ✅ **QC checks** with configurable rules  
* 📤 **Export clean dataset** for analysis  
* 📊 **SQL view** (`vw_firm_panel_latest`) for firm-year panel data  

---

## 📁 Project Structure

```

TEAM_6_FirmDataHub/
│
├── sql/                       # Database schema & seed data
│   └── schema_and_seed.sql
│
├── etl/                       # ETL Python scripts
│   ├── import_firms.py        # Import firm catalog
│   ├── create_snapshot.py     # Create snapshot/version
│   ├── import_panel.py        # Import 38 variables panel data
│   ├── qc_checks.py           # Run QC checks and export report
│   └── export_panel.py        # Export clean dataset
│
├── data/                      # Input data files
│   ├── team_tickers.csv       # 10 tickers of the group
│   ├── firms.xlsx             # Firm catalog
│   └── panel_2020_2024.xlsx   # Panel data (10 tickers × 5 years)
│
├── outputs/                   # Generated outputs
│   ├── qc_report.csv          # QC report
│   └── panel_latest.csv       # Clean dataset
│
└── README.md                   # Documentation

```

---

## ⚙️ Installation & Usage

### 1. Clone the repository
```bash
git clone https://github.com/phuc0401/TEAM_6_FirmDataHub.git
cd TEAM_6_FirmDataHub
```




### 2. Initialize Database
```bash
mysql -u root -p < sql/schema_and_seed.sql
```
### 3. Import Firm Catalog
```bash
python etl/import_firms.py
```
### 4. Create Snapshot
```bash
python etl/create_snapshot.py --source Vietstock --year 2022 --tag v1
```
### 5. Import Panel Data
```bash
python etl/import_panel.py
```
### 6. Run Quality Checks
```bash
python etl/qc_checks.py
```
### 7. Export Clean Dataset
```bash
python etl/export_panel.py
```

---

## 📊 Quality Control Rules

* Ownership ratios ∈ [0,1]  
* Shares outstanding > 0  
* Total assets ≥ 0  
* Current liabilities ≥ 0  
* Growth ratio within [-0.95, 5.0]  
* Market value ≈ shares_outstanding × share_price (within tolerance)  

Errors are logged in `outputs/qc_report.csv` with columns:  
`ticker, fiscal_year, field_name, error_type, message`

---

## 📝 Handling Missing Data

* Missing variables stored as `NULL` or left blank  
* Reasons for missing data documented (e.g., company did not disclose R&D)  
* Consistency across years maintained  

---

## 🔎 Reproducibility

To reproduce results:
1. Use `sql/schema_and_seed.sql` to create schema and seed data  
2. Place Excel/CSV files in `data/`  
3. Run ETL scripts in order (Steps 3–7)  
4. Outputs will be regenerated in `outputs/`  



