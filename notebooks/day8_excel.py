import sqlite3
import pandas as pd
from datetime import datetime


# SETUP

conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")
report_date = datetime.now().strftime("%B %d, %Y")
output_path = r"D:\DojoWorks\outputs\dojoworks_q1_2026_report.xlsx"

print("=" * 60)
print("   DOJOWORKS  2026  EXCEL REPORT")
print(f"   Generated: {report_date}")
print("=" * 60)


# STEP 1  EXTRACT DATA

print("\n[Step 1] Extracting data...")

df_region_sales = pd.read_sql_query("""
    SELECT region, SUM(amount) as total_sales, COUNT(*) as transactions
    FROM sales
    GROUP BY region
    ORDER BY total_sales DESC
""", conn)

df_top_employees = pd.read_sql_query("""
    SELECT employees.name, employees.region, employees.department,
           SUM(sales.amount) as total_sales, COUNT(sales.id) as total_transactions
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    GROUP BY employees.name
    ORDER BY total_sales DESC
""", conn)

df_monthly = pd.read_sql_query("""
    SELECT sale_date, amount, region, product
    FROM sales
    ORDER BY sale_date ASC
""", conn)

df_clients = pd.read_sql_query("""
    SELECT clients.name as client, clients.country, 
           clients.revenue, employees.name as account_manager,
           employees.region
    FROM clients
    INNER JOIN employees ON clients.account_manager_id = employees.id
    ORDER BY clients.revenue DESC
""", conn)

df_reports = pd.read_sql_query("""
    SELECT employees.name, employees.region, 
           reports.report_date, reports.status
    FROM reports
    INNER JOIN employees ON reports.submitted_by = employees.id
    ORDER BY reports.report_date ASC
""", conn)

# key metrics
total_revenue      = df_region_sales['total_sales'].sum()
top_region         = df_region_sales.iloc[0]['region']
top_region_sales   = df_region_sales.iloc[0]['total_sales']
top_employee       = df_top_employees.iloc[0]['name']
top_employee_sales = df_top_employees.iloc[0]['total_sales']
low_region         = df_region_sales.iloc[-1]['region']
low_region_sales   = df_region_sales.iloc[-1]['total_sales']

print("   Data extracted successfully!")


# STEP 2  BUILD EXCEL FILE

print("\n[Step 2] Building Excel report...")

writer = pd.ExcelWriter(output_path, engine='xlsxwriter')
workbook = writer.book

#  DEFINE STYLES 
title_format = workbook.add_format({
    'bold': True, 'font_size': 16,
    'font_color': '#FFFFFF', 'bg_color': '#378ADD',
    'align': 'center', 'valign': 'vcenter',
    'border': 0
})
header_format = workbook.add_format({
    'bold': True, 'font_size': 11,
    'font_color': '#FFFFFF', 'bg_color': '#1D9E75',
    'align': 'center', 'valign': 'vcenter',
    'border': 1
})
label_format = workbook.add_format({
    'bold': True, 'font_size': 11,
    'font_color': '#0C447C',
    'bg_color': '#E6F1FB',
    'border': 1
})
value_format = workbook.add_format({
    'font_size': 11, 'border': 1,
    'num_format': '$#,##0.00'
})
text_format = workbook.add_format({
    'font_size': 11, 'border': 1
})
row_even = workbook.add_format({
    'font_size': 10, 'border': 1,
    'bg_color': '#F1EFE8'
})
row_odd = workbook.add_format({
    'font_size': 10, 'border': 1,
    'bg_color': '#FFFFFF'
})
row_even_money = workbook.add_format({
    'font_size': 10, 'border': 1,
    'bg_color': '#F1EFE8', 'num_format': '$#,##0.00'
})
row_odd_money = workbook.add_format({
    'font_size': 10, 'border': 1,
    'bg_color': '#FFFFFF', 'num_format': '$#,##0.00'
})
green_format = workbook.add_format({
    'bold': True, 'font_color': '#FFFFFF',
    'bg_color': '#1D9E75', 'border': 1,
    'align': 'center', 'font_size': 10
})
orange_format = workbook.add_format({
    'bold': True, 'font_color': '#FFFFFF',
    'bg_color': '#BA7517', 'border': 1,
    'align': 'center', 'font_size': 10
})


# SHEET 1  EXECUTIVE SUMMARY

ws1 = workbook.add_worksheet('Executive Summary')
ws1.set_column('A:A', 35)
ws1.set_column('B:B', 30)
ws1.set_row(0, 40)

ws1.merge_range('A1:B1', 'DojoWorks Q1 2026  Executive Summary', title_format)

summary_data = [
    ('Report Date',            report_date),
    ('Total Q1 Revenue',       f"${total_revenue:,.2f}"),
    ('Total Transactions',     str(df_region_sales['transactions'].sum())),
    ('Top Performing Region',  f"{top_region} (${top_region_sales:,.2f})"),
    ('Lowest Performing Region', f"{low_region} (${low_region_sales:,.2f})"),
    ('Top Sales Employee',     f"{top_employee} (${top_employee_sales:,.2f})"),
    ('Total Clients',          str(len(df_clients))),
    ('Approved Reports',       str(len(df_reports[df_reports['status'] == 'Approved']))),
    ('Pending Reports',        str(len(df_reports[df_reports['status'] == 'Pending']))),
]

for i, (label, value) in enumerate(summary_data):
    ws1.write(i + 2, 0, label, label_format)
    ws1.write(i + 2, 1, value, text_format)

# recommendation box
ws1.merge_range('A13:B13', 'RECOMMENDATION', header_format)
ws1.merge_range('A14:B16',
    f"Focus Q2 resources on {low_region} region to close the performance gap. "
    f"Replicate {top_region} strategies globally. "
    f"Follow up on {len(df_reports[df_reports['status'] == 'Pending'])} pending report submissions.",
    workbook.add_format({'font_size': 11, 'text_wrap': True, 'border': 1, 'valign': 'top'})
)
ws1.set_row(13, 20)
ws1.set_row(14, 20)
ws1.set_row(15, 20)

print("   Sheet 1  Executive Summary done!")


# SHEET 2 — REGIONAL SALES

ws2 = workbook.add_worksheet('Regional Sales')
ws2.set_column('A:A', 20)
ws2.set_column('B:B', 20)
ws2.set_column('C:C', 20)
ws2.set_row(0, 35)

ws2.merge_range('A1:C1', 'DojoWorks Q1 2026  Regional Sales', title_format)

headers = ['Region', 'Total Sales', 'Transactions']
for col, header in enumerate(headers):
    ws2.write(1, col, header, header_format)

for i, row in df_region_sales.iterrows():
    fmt      = row_even if i % 2 == 0 else row_odd
    fmt_money = row_even_money if i % 2 == 0 else row_odd_money
    ws2.write(i + 2, 0, row['region'],        fmt)
    ws2.write(i + 2, 1, row['total_sales'],   fmt_money)
    ws2.write(i + 2, 2, row['transactions'],  fmt)

print("   Sheet 2  Regional Sales done!")


# SHEET 3 — TOP EMPLOYEES

ws3 = workbook.add_worksheet('Top Employees')
ws3.set_column('A:A', 25)
ws3.set_column('B:B', 15)
ws3.set_column('C:C', 18)
ws3.set_column('D:D', 18)
ws3.set_column('E:E', 20)
ws3.set_row(0, 35)

ws3.merge_range('A1:E1', 'DojoWorks Q1 2026  Employee Performance', title_format)

headers = ['Name', 'Region', 'Department', 'Total Sales', 'Transactions']
for col, header in enumerate(headers):
    ws3.write(1, col, header, header_format)

for i, row in df_top_employees.iterrows():
    fmt       = row_even if i % 2 == 0 else row_odd
    fmt_money = row_even_money if i % 2 == 0 else row_odd_money
    ws3.write(i + 2, 0, row['name'],               fmt)
    ws3.write(i + 2, 1, row['region'],             fmt)
    ws3.write(i + 2, 2, row['department'],         fmt)
    ws3.write(i + 2, 3, row['total_sales'],        fmt_money)
    ws3.write(i + 2, 4, row['total_transactions'], fmt)

print("   Sheet 3  Top Employees done!")


# SHEET 4 — CLIENTS

ws4 = workbook.add_worksheet('Clients')
ws4.set_column('A:A', 25)
ws4.set_column('B:B', 18)
ws4.set_column('C:C', 18)
ws4.set_column('D:D', 25)
ws4.set_column('E:E', 15)
ws4.set_row(0, 35)

ws4.merge_range('A1:E1', 'DojoWorks Q1 2026  Client Overview', title_format)

headers = ['Client', 'Country', 'Revenue', 'Account Manager', 'Region']
for col, header in enumerate(headers):
    ws4.write(1, col, header, header_format)

for i, row in df_clients.iterrows():
    fmt       = row_even if i % 2 == 0 else row_odd
    fmt_money = row_even_money if i % 2 == 0 else row_odd_money
    ws4.write(i + 2, 0, row['client'],          fmt)
    ws4.write(i + 2, 1, row['country'],         fmt)
    ws4.write(i + 2, 2, row['revenue'],         fmt_money)
    ws4.write(i + 2, 3, row['account_manager'], fmt)
    ws4.write(i + 2, 4, row['region'],          fmt)

print("   Sheet 4  Clients done!")


# SHEET 5  REPORTS

ws5 = workbook.add_worksheet('Reports')
ws5.set_column('A:A', 25)
ws5.set_column('B:B', 15)
ws5.set_column('C:C', 20)
ws5.set_column('D:D', 15)
ws5.set_row(0, 35)

ws5.merge_range('A1:D1', 'DojoWorks Q1 2026  Report Submissions', title_format)

headers = ['Employee', 'Region', 'Report Date', 'Status']
for col, header in enumerate(headers):
    ws5.write(1, col, header, header_format)

for i, row in df_reports.iterrows():
    fmt        = row_even if i % 2 == 0 else row_odd
    status_fmt = green_format if row['status'] == 'Approved' else orange_format
    ws5.write(i + 2, 0, row['name'],        fmt)
    ws5.write(i + 2, 1, row['region'],      fmt)
    ws5.write(i + 2, 2, row['report_date'], fmt)
    ws5.write(i + 2, 3, row['status'],      status_fmt)

print("   Sheet 5  Reports done!")


# SAVE FILE

writer.close()
conn.close()

print()
print("=" * 60)
print("   EXCEL REPORT COMPLETE!")
print(f"   Saved to: {output_path}")
print("=" * 60)