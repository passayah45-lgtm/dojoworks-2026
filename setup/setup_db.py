import sqlite3
import os

# Create database in your data folder
db_path = r"D:\DojoWorks\data\dojoworks.db"

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# --- EMPLOYEES TABLE ---
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY,
    name TEXT,
    region TEXT,
    department TEXT,
    salary REAL,
    hire_date TEXT
)
""")

cursor.executemany("INSERT INTO employees VALUES (?,?,?,?,?,?)", [
    (1, 'Alice Tan',     'APAC',   'Sales',     72000, '2021-03-15'),
    (2, 'Bruno Silva',   'LATAM',  'Sales',     65000, '2020-07-01'),
    (3, 'Chloe Dupont',  'EMEA',   'Analytics', 80000, '2019-11-20'),
    (4, 'David Kim',     'APAC',   'Analytics', 78000, '2022-01-10'),
    (5, 'Eva Rossi',     'EMEA',   'Sales',     69000, '2021-06-05'),
    (6, 'Felix Okafor',  'Africa', 'Sales',     60000, '2023-02-28'),
    (7, 'Grace Chen',    'APAC',   'Sales',     74000, '2020-09-14'),
    (8, 'Hiro Nakamura', 'APAC',   'Analytics', 82000, '2018-05-30'),
    (9, 'Isla Brown',    'EMEA',   'Sales',     67000, '2022-08-19'),
    (10,'James Osei',    'Africa', 'Analytics', 63000, '2023-06-01'),
])

# --- SALES TABLE ---
cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER,
    product TEXT,
    amount REAL,
    sale_date TEXT,
    region TEXT
)
""")

cursor.executemany("INSERT INTO sales VALUES (?,?,?,?,?,?)", [
    (1,  1, 'Analytics Pro',  12000, '2026-01-10', 'APAC'),
    (2,  1, 'Data Suite',      8500, '2026-02-14', 'APAC'),
    (3,  2, 'Analytics Pro',   9500, '2026-01-22', 'LATAM'),
    (4,  2, 'Report Tool',     4000, '2026-03-05', 'LATAM'),
    (5,  3, 'Data Suite',     15000, '2026-01-18', 'EMEA'),
    (6,  3, 'Analytics Pro',  13000, '2026-02-28', 'EMEA'),
    (7,  4, 'Report Tool',     6000, '2026-01-30', 'APAC'),
    (8,  5, 'Data Suite',     11000, '2026-02-10', 'EMEA'),
    (9,  6, 'Analytics Pro',   7000, '2026-03-15', 'Africa'),
    (10, 7, 'Report Tool',     5500, '2026-01-25', 'APAC'),
    (11, 7, 'Data Suite',      9000, '2026-02-20', 'APAC'),
    (12, 8, 'Analytics Pro',  14000, '2026-03-01', 'APAC'),
    (13, 9, 'Report Tool',     4500, '2026-02-05', 'EMEA'),
    (14,10, 'Data Suite',      8000, '2026-03-20', 'Africa'),
    (15, 5, 'Analytics Pro',  10000, '2026-03-25', 'EMEA'),
])

# --- CLIENTS TABLE ---
cursor.execute("""
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY,
    name TEXT,
    country TEXT,
    account_manager_id INTEGER,
    revenue REAL
)
""")

cursor.executemany("INSERT INTO clients VALUES (?,?,?,?,?)", [
    (1, 'TechCorp Japan',    'Japan',       1,  95000),
    (2, 'MegaRetail Brazil', 'Brazil',      2,  72000),
    (3, 'EuroFinance AG',    'Germany',     3, 130000),
    (4, 'SingaTrade Ltd',    'Singapore',   4,  88000),
    (5, 'AfriLogix',         'Nigeria',     6,  45000),
    (6, 'AusPower Co',       'Australia',   7,  61000),
    (7, 'NordicBank',        'Sweden',      5, 110000),
    (8, 'KoreaNet',          'South Korea', 8,  99000),
    (9, 'LatinoHub',         'Mexico',      2,  53000),
    (10,'GhanaGrow',         'Ghana',      10,  40000),
])

# --- REPORTS TABLE ---
cursor.execute("""
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY,
    submitted_by INTEGER,
    region TEXT,
    report_date TEXT,
    status TEXT
)
""")

cursor.executemany("INSERT INTO reports VALUES (?,?,?,?,?)", [
    (1,  1, 'APAC',   '2026-01-31', 'Approved'),
    (2,  3, 'EMEA',   '2026-01-31', 'Approved'),
    (3,  2, 'LATAM',  '2026-01-31', 'Pending'),
    (4,  4, 'APAC',   '2026-02-28', 'Approved'),
    (5,  5, 'EMEA',   '2026-02-28', 'Approved'),
    (6,  7, 'APAC',   '2026-02-28', 'Approved'),
    (7,  8, 'APAC',   '2026-03-31', 'Approved'),
    (8,  9, 'EMEA',   '2026-03-31', 'Pending'),
    (9,  1, 'APAC',   '2026-03-31', 'Approved'),
    (10, 3, 'EMEA',   '2026-03-31', 'Approved'),
])

conn.commit()
conn.close()

print("DojoWorks database created successfully!")
print(f"Location: {db_path}")
print("Tables created: employees, sales, clients, reports")