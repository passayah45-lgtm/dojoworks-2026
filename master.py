import sqlite3
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from datetime import datetime
import os

# SETUP

START_TIME = datetime.now()
report_date = START_TIME.strftime("%B %d, %Y")
db_path = r"D:\DojoWorks\data\dojoworks.db"
outputs = r"D:\DojoWorks\outputs"

print("=" * 60)
print("   DOJOWORKS MASTER PIPELINE")
print(f"   Started: {START_TIME.strftime('%H:%M:%S')}")
print("=" * 60)


# STEP 1 - CHECK DATABASE

print("\n[Step 1] Checking database...")

if not os.path.exists(db_path):
    print("   ERROR: Database not found!")
    print("   Run setup/setup_db.py first!")
    exit()

conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [t[0] for t in cursor.fetchall()]

print(f"   Database found!")
print(f"   Tables: {', '.join(tables)}")


# STEP 2 - EXTRACT DATA

print("\n[Step 2] Extracting data...")

df_employees = pd.read_sql_query("SELECT * FROM employees", conn)
df_sales = pd.read_sql_query("SELECT * FROM sales", conn)
df_clients = pd.read_sql_query("SELECT * FROM clients", conn)
df_reports = pd.read_sql_query("SELECT * FROM reports", conn)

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

df_monthly = pd.read_sql_query("SELECT sale_date, amount FROM sales", conn)
df_monthly['sale_date'] = pd.to_datetime(df_monthly['sale_date'])
df_monthly['month'] = df_monthly['sale_date'].dt.strftime('%b %Y')
df_monthly['month_order'] = df_monthly['sale_date'].dt.to_period('M')
month_order = df_monthly.groupby('month')['month_order'].min().sort_values()
df_monthly_grouped = df_monthly.groupby('month')['amount'].sum().reset_index()
df_monthly_grouped = df_monthly_grouped.set_index('month').loc[month_order.index].reset_index()

df_client_revenue = pd.read_sql_query("""
    SELECT employees.region, SUM(clients.revenue) as total_revenue,
           COUNT(clients.id) as total_clients
    FROM clients
    INNER JOIN employees ON clients.account_manager_id = employees.id
    GROUP BY employees.region
    ORDER BY total_revenue DESC
""", conn)

df_clients_full = pd.read_sql_query("""
    SELECT clients.name as client, clients.country,
           clients.revenue, employees.name as account_manager,
           employees.region
    FROM clients
    INNER JOIN employees ON clients.account_manager_id = employees.id
    ORDER BY clients.revenue DESC
""", conn)

df_reports_full = pd.read_sql_query("""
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
approved_reports   = len(df_reports_full[df_reports_full['status'] == 'Approved'])
pending_reports    = len(df_reports_full[df_reports_full['status'] == 'Pending'])

print(f"   Employees   : {len(df_employees)} rows")
print(f"   Sales       : {len(df_sales)} rows")
print(f"   Clients     : {len(df_clients)} rows")
print(f"   Reports     : {len(df_reports)} rows")
print("   Data extracted successfully!")


# STEP 3 - GENERATE CHARTS

print("\n[Step 3] Generating charts...")

def save_chart(fig, filename):
    path = os.path.join(outputs, filename)
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return path

def chart_to_image(fig, width=15*cm, height=8*cm):
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close(fig)
    return Image(buf, width=width, height=height)

chart_colors = ['#378ADD', '#1D9E75', '#BA7517', '#D4537E']

# Chart 1 - sales per region
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(df_region_sales['region'], df_region_sales['total_sales'], color=chart_colors)
ax.set_title('Total Sales per Region', fontweight='bold', pad=12)
ax.set_xlabel('Region')
ax.set_ylabel('Sales ($)')
for bar, value in zip(bars, df_region_sales['total_sales']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 200,
            f"${value:,.0f}", ha='center', fontsize=9)
plt.tight_layout()
chart1_path = save_chart(fig, 'master_chart1_region_sales.png')
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(df_region_sales['region'], df_region_sales['total_sales'], color=chart_colors)
ax.set_title('Total Sales per Region', fontweight='bold', pad=12)
ax.set_xlabel('Region')
ax.set_ylabel('Sales ($)')
for bar, value in zip(bars, df_region_sales['total_sales']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 200,
            f"${value:,.0f}", ha='center', fontsize=9)
plt.tight_layout()
chart1_img = chart_to_image(fig)
print("   Chart 1 done!")

# Chart 2 - monthly trend
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(df_monthly_grouped['month'], df_monthly_grouped['amount'],
        marker='o', color='#378ADD', linewidth=2)
ax.fill_between(range(len(df_monthly_grouped)), df_monthly_grouped['amount'],
                alpha=0.1, color='#378ADD')
ax.set_title('Monthly Sales Trend', fontweight='bold', pad=12)
ax.set_xlabel('Month')
ax.set_ylabel('Sales ($)')
ax.set_xticks(range(len(df_monthly_grouped)))
ax.set_xticklabels(df_monthly_grouped['month'], rotation=15)
for i, row in df_monthly_grouped.iterrows():
    ax.text(i, row['amount'] + 300, f"${row['amount']:,.0f}", ha='center', fontsize=9)
plt.tight_layout()
chart2_path = save_chart(fig, 'master_chart2_monthly_trend.png')
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(df_monthly_grouped['month'], df_monthly_grouped['amount'],
        marker='o', color='#378ADD', linewidth=2)
ax.fill_between(range(len(df_monthly_grouped)), df_monthly_grouped['amount'],
                alpha=0.1, color='#378ADD')
ax.set_title('Monthly Sales Trend', fontweight='bold', pad=12)
ax.set_xlabel('Month')
ax.set_ylabel('Sales ($)')
ax.set_xticks(range(len(df_monthly_grouped)))
ax.set_xticklabels(df_monthly_grouped['month'], rotation=15)
plt.tight_layout()
chart2_img = chart_to_image(fig)
print("   Chart 2 done!")

# Chart 3 - top employees
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(df_top_employees['name'], df_top_employees['total_sales'], color='#1D9E75')
ax.set_title('Top Employees by Sales', fontweight='bold', pad=12)
ax.set_xlabel('Total Sales ($)')
for i, value in enumerate(df_top_employees['total_sales']):
    ax.text(value + 100, i, f"${value:,.0f}", va='center', fontsize=9)
plt.tight_layout()
chart3_path = save_chart(fig, 'master_chart3_top_employees.png')
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(df_top_employees['name'], df_top_employees['total_sales'], color='#1D9E75')
ax.set_title('Top Employees by Sales', fontweight='bold', pad=12)
ax.set_xlabel('Total Sales ($)')
for i, value in enumerate(df_top_employees['total_sales']):
    ax.text(value + 100, i, f"${value:,.0f}", va='center', fontsize=9)
plt.tight_layout()
chart3_img = chart_to_image(fig)
print("   Chart 3 done!")

# Chart 4 - client revenue
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(df_client_revenue['region'], df_client_revenue['total_revenue'], color='#BA7517')
ax.set_title('Client Revenue per Region', fontweight='bold', pad=12)
ax.set_xlabel('Region')
ax.set_ylabel('Revenue ($)')
for i, value in enumerate(df_client_revenue['total_revenue']):
    ax.text(i, value + 500, f"${value:,.0f}", ha='center', fontsize=9)
plt.tight_layout()
chart4_path = save_chart(fig, 'master_chart4_client_revenue.png')
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(df_client_revenue['region'], df_client_revenue['total_revenue'], color='#BA7517')
ax.set_title('Client Revenue per Region', fontweight='bold', pad=12)
ax.set_xlabel('Region')
ax.set_ylabel('Revenue ($)')
for i, value in enumerate(df_client_revenue['total_revenue']):
    ax.text(i, value + 500, f"${value:,.0f}", ha='center', fontsize=9)
plt.tight_layout()
chart4_img = chart_to_image(fig)
print("   Chart 4 done!")

# Chart 5 - report status
df_report_status = df_reports_full.groupby('status').size().reset_index(name='total')
fig, ax = plt.subplots(figsize=(6, 4))
ax.pie(df_report_status['total'],
       labels=df_report_status['status'],
       colors=['#1D9E75', '#BA7517'],
       autopct='%1.1f%%',
       startangle=90)
ax.set_title('Report Submission Status', fontweight='bold', pad=12)
plt.tight_layout()
chart5_path = save_chart(fig, 'master_chart5_report_status.png')
fig, ax = plt.subplots(figsize=(6, 4))
ax.pie(df_report_status['total'],
       labels=df_report_status['status'],
       colors=['#1D9E75', '#BA7517'],
       autopct='%1.1f%%',
       startangle=90)
ax.set_title('Report Submission Status', fontweight='bold', pad=12)
plt.tight_layout()
chart5_img = chart_to_image(fig, width=10*cm, height=8*cm)
print("   Chart 5 done!")


# STEP 4 - GENERATE EXCEL REPORT

print("\n[Step 4] Generating Excel report...")

excel_path = os.path.join(outputs, 'master_dojoworks_report.xlsx')
writer = pd.ExcelWriter(excel_path, engine='xlsxwriter')
workbook = writer.book

title_format = workbook.add_format({
    'bold': True, 'font_size': 16,
    'font_color': '#FFFFFF', 'bg_color': '#378ADD',
    'align': 'center', 'valign': 'vcenter', 'border': 0
})
header_format = workbook.add_format({
    'bold': True, 'font_size': 11,
    'font_color': '#FFFFFF', 'bg_color': '#1D9E75',
    'align': 'center', 'valign': 'vcenter', 'border': 1
})
label_format = workbook.add_format({
    'bold': True, 'font_size': 11,
    'font_color': '#0C447C', 'bg_color': '#E6F1FB', 'border': 1
})
text_format = workbook.add_format({'font_size': 11, 'border': 1})
row_even = workbook.add_format({'font_size': 10, 'border': 1, 'bg_color': '#F1EFE8'})
row_odd = workbook.add_format({'font_size': 10, 'border': 1, 'bg_color': '#FFFFFF'})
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
    'bg_color': '#1D9E75', 'border': 1, 'align': 'center', 'font_size': 10
})
orange_format = workbook.add_format({
    'bold': True, 'font_color': '#FFFFFF',
    'bg_color': '#BA7517', 'border': 1, 'align': 'center', 'font_size': 10
})

# Sheet 1 - Executive Summary
ws1 = workbook.add_worksheet('Executive Summary')
ws1.set_column('A:A', 35)
ws1.set_column('B:B', 30)
ws1.set_row(0, 40)
ws1.merge_range('A1:B1', 'DojoWorks Q1 2026 - Executive Summary', title_format)

summary_data = [
    ('Report Date',              report_date),
    ('Total Q1 Revenue',         f"${total_revenue:,.2f}"),
    ('Total Transactions',       str(len(df_sales))),
    ('Top Performing Region',    f"{top_region} (${top_region_sales:,.2f})"),
    ('Lowest Performing Region', f"{low_region} (${low_region_sales:,.2f})"),
    ('Top Sales Employee',       f"{top_employee} (${top_employee_sales:,.2f})"),
    ('Total Clients',            str(len(df_clients))),
    ('Approved Reports',         str(approved_reports)),
    ('Pending Reports',          str(pending_reports)),
]
for i, (label, value) in enumerate(summary_data):
    ws1.write(i + 2, 0, label, label_format)
    ws1.write(i + 2, 1, value, text_format)

ws1.merge_range('A13:B13', 'RECOMMENDATION', header_format)
ws1.merge_range('A14:B16',
    f"Focus Q2 resources on {low_region} region. "
    f"Replicate {top_region} strategies globally. "
    f"Follow up on {pending_reports} pending submissions.",
    workbook.add_format({'font_size': 11, 'text_wrap': True, 'border': 1, 'valign': 'top'})
)
print("   Sheet 1 done!")

# Sheet 2 - Regional Sales
ws2 = workbook.add_worksheet('Regional Sales')
ws2.set_column('A:A', 20)
ws2.set_column('B:C', 20)
ws2.set_row(0, 35)
ws2.merge_range('A1:C1', 'DojoWorks Q1 2026 - Regional Sales', title_format)
for col, header in enumerate(['Region', 'Total Sales', 'Transactions']):
    ws2.write(1, col, header, header_format)
for i, row in df_region_sales.iterrows():
    fmt = row_even if i % 2 == 0 else row_odd
    fmt_m = row_even_money if i % 2 == 0 else row_odd_money
    ws2.write(i + 2, 0, row['region'], fmt)
    ws2.write(i + 2, 1, row['total_sales'], fmt_m)
    ws2.write(i + 2, 2, row['transactions'], fmt)
ws2.insert_image('E2', chart1_path, {'x_scale': 0.7, 'y_scale': 0.7})
print("   Sheet 2 done!")

# Sheet 3 - Top Employees
ws3 = workbook.add_worksheet('Top Employees')
ws3.set_column('A:A', 25)
ws3.set_column('B:E', 18)
ws3.set_row(0, 35)
ws3.merge_range('A1:E1', 'DojoWorks Q1 2026 - Employee Performance', title_format)
for col, header in enumerate(['Name', 'Region', 'Department', 'Total Sales', 'Transactions']):
    ws3.write(1, col, header, header_format)
for i, row in df_top_employees.iterrows():
    fmt = row_even if i % 2 == 0 else row_odd
    fmt_m = row_even_money if i % 2 == 0 else row_odd_money
    ws3.write(i + 2, 0, row['name'], fmt)
    ws3.write(i + 2, 1, row['region'], fmt)
    ws3.write(i + 2, 2, row['department'], fmt)
    ws3.write(i + 2, 3, row['total_sales'], fmt_m)
    ws3.write(i + 2, 4, row['total_transactions'], fmt)
ws3.insert_image('G2', chart3_path, {'x_scale': 0.7, 'y_scale': 0.7})
print("   Sheet 3 done!")

# Sheet 4 - Clients
ws4 = workbook.add_worksheet('Clients')
ws4.set_column('A:A', 25)
ws4.set_column('B:E', 18)
ws4.set_row(0, 35)
ws4.merge_range('A1:E1', 'DojoWorks Q1 2026 - Client Overview', title_format)
for col, header in enumerate(['Client', 'Country', 'Revenue', 'Account Manager', 'Region']):
    ws4.write(1, col, header, header_format)
for i, row in df_clients_full.iterrows():
    fmt = row_even if i % 2 == 0 else row_odd
    fmt_m = row_even_money if i % 2 == 0 else row_odd_money
    ws4.write(i + 2, 0, row['client'], fmt)
    ws4.write(i + 2, 1, row['country'], fmt)
    ws4.write(i + 2, 2, row['revenue'], fmt_m)
    ws4.write(i + 2, 3, row['account_manager'], fmt)
    ws4.write(i + 2, 4, row['region'], fmt)
ws4.insert_image('G2', chart4_path, {'x_scale': 0.7, 'y_scale': 0.7})
print("   Sheet 4 done!")

# Sheet 5 - Reports
ws5 = workbook.add_worksheet('Reports')
ws5.set_column('A:A', 25)
ws5.set_column('B:D', 18)
ws5.set_row(0, 35)
ws5.merge_range('A1:D1', 'DojoWorks Q1 2026 - Report Submissions', title_format)
for col, header in enumerate(['Employee', 'Region', 'Report Date', 'Status']):
    ws5.write(1, col, header, header_format)
for i, row in df_reports_full.iterrows():
    fmt = row_even if i % 2 == 0 else row_odd
    status_fmt = green_format if row['status'] == 'Approved' else orange_format
    ws5.write(i + 2, 0, row['name'], fmt)
    ws5.write(i + 2, 1, row['region'], fmt)
    ws5.write(i + 2, 2, row['report_date'], fmt)
    ws5.write(i + 2, 3, row['status'], status_fmt)
ws5.insert_image('F2', chart5_path, {'x_scale': 0.7, 'y_scale': 0.7})
print("   Sheet 5 done!")

writer.close()
print("   Excel report saved!")


# STEP 5 - GENERATE PDF REPORT
 
print("\n[Step 5] Generating PDF report...")

pdf_path = os.path.join(outputs, 'master_dojoworks_report.pdf')
doc = SimpleDocTemplate(
    pdf_path, pagesize=A4,
    rightMargin=2*cm, leftMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm
)

brand_style = ParagraphStyle(
    'Brand', fontSize=13, fontName='Helvetica',
    textColor=colors.white, backColor=colors.HexColor('#0C447C'),
    alignment=1, spaceAfter=0, spaceBefore=0,
    leftIndent=-20, rightIndent=-20, borderPadding=8
)
title_style = ParagraphStyle(
    'Title', fontSize=20, fontName='Helvetica-Bold',
    textColor=colors.white, backColor=colors.HexColor('#378ADD'),
    alignment=1, spaceAfter=6, spaceBefore=6,
    leftIndent=-20, rightIndent=-20, borderPadding=12
)
subtitle_style = ParagraphStyle(
    'Subtitle', fontSize=11, fontName='Helvetica',
    textColor=colors.HexColor('#5F5E5A'),
    alignment=1, spaceAfter=20
)
section_style = ParagraphStyle(
    'Section', fontSize=13, fontName='Helvetica-Bold',
    textColor=colors.white, backColor=colors.HexColor('#1D9E75'),
    spaceBefore=16, spaceAfter=8,
    leftIndent=-20, rightIndent=-20, borderPadding=8
)
body_style = ParagraphStyle(
    'Body', fontSize=10, fontName='Helvetica',
    textColor=colors.HexColor('#2C2C2A'),
    spaceAfter=6, leading=16
)
metric_label = ParagraphStyle(
    'MetricLabel', fontSize=10, fontName='Helvetica-Bold',
    textColor=colors.HexColor('#0C447C')
)

def base_table_style():
    return [
        ('BACKGROUND',     (0, 0), (-1, 0),  colors.HexColor('#1D9E75')),
        ('TEXTCOLOR',      (0, 0), (-1, 0),  colors.white),
        ('FONTNAME',       (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',       (0, 0), (-1, 0),  10),
        ('ALIGN',          (0, 0), (-1, 0),  'CENTER'),
        ('FONTNAME',       (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',       (0, 1), (-1, -1), 9),
        ('GRID',           (0, 0), (-1, -1), 0.5, colors.HexColor('#D3D1C7')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.HexColor('#F1EFE8'), colors.white]),
        ('VALIGN',         (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING',     (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING',  (0, 0), (-1, -1), 6),
    ]

story = []

# title
story.append(Paragraph('DojoWorks', brand_style))
story.append(Paragraph('Q1 2026 Performance Report', title_style))
story.append(Spacer(1, 20))
story.append(Paragraph(f'Generated: {report_date}', subtitle_style))
story.append(Spacer(1, 16))

# executive summary
story.append(Paragraph('Executive Summary', section_style))
summary_items = [
    ('Total Q1 Revenue',           f"${total_revenue:,.2f}"),
    ('Total Transactions',         str(len(df_sales))),
    ('Top Performing Region',      f"{top_region} - ${top_region_sales:,.2f}"),
    ('Lowest Performing Region',   f"{low_region} - ${low_region_sales:,.2f}"),
    ('Top Sales Employee',         f"{top_employee} - ${top_employee_sales:,.2f}"),
    ('Total Clients',              str(len(df_clients))),
    ('Approved Reports',           str(approved_reports)),
    ('Pending Reports',            str(pending_reports)),
]
summary_data = [['Metric', 'Value']] + \
    [[Paragraph(k, metric_label), Paragraph(v, body_style)]
     for k, v in summary_items]
summary_table = Table(summary_data, colWidths=[8*cm, 9*cm])
summary_table.setStyle(TableStyle(base_table_style()))
story.append(summary_table)
story.append(Spacer(1, 12))

story.append(Paragraph('Recommendation', section_style))
story.append(Paragraph(
    f"Focus Q2 resources on <b>{low_region}</b> region to close the performance gap. "
    f"Replicate <b>{top_region}</b> strategies globally. "
    f"Follow up on <b>{pending_reports}</b> pending report submissions immediately.",
    body_style
))

# regional sales
story.append(Paragraph('Regional Sales', section_style))
region_data = [['Region', 'Total Sales', 'Transactions']]
for _, row in df_region_sales.iterrows():
    region_data.append([row['region'], f"${row['total_sales']:,.2f}", str(row['transactions'])])
region_table = Table(region_data, colWidths=[6*cm, 6*cm, 5*cm])
region_table.setStyle(TableStyle(base_table_style()))
story.append(region_table)
story.append(Spacer(1, 12))
story.append(chart1_img)
story.append(Spacer(1, 12))

# monthly trend
story.append(Paragraph('Monthly Sales Trend', section_style))
story.append(chart2_img)
story.append(Spacer(1, 12))

# employee performance
story.append(Paragraph('Employee Performance', section_style))
emp_data = [['Name', 'Region', 'Department', 'Total Sales']]
for _, row in df_top_employees.iterrows():
    emp_data.append([row['name'], row['region'], row['department'], f"${row['total_sales']:,.2f}"])
emp_table = Table(emp_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
emp_table.setStyle(TableStyle(base_table_style()))
story.append(emp_table)
story.append(Spacer(1, 12))
story.append(chart3_img)
story.append(Spacer(1, 12))

# client overview
story.append(Paragraph('Client Overview', section_style))
client_data = [['Client', 'Country', 'Revenue', 'Account Manager']]
for _, row in df_clients_full.iterrows():
    client_data.append([row['client'], row['country'], f"${row['revenue']:,.2f}", row['account_manager']])
client_table = Table(client_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
client_table.setStyle(TableStyle(base_table_style()))
story.append(client_table)
story.append(Spacer(1, 12))
story.append(chart4_img)
story.append(Spacer(1, 12))

# report submissions
story.append(Paragraph('Report Submissions', section_style))
report_data = [['Employee', 'Region', 'Report Date', 'Status']]
for _, row in df_reports_full.iterrows():
    report_data.append([row['name'], row['region'], row['report_date'], row['status']])
report_table = Table(report_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
report_style = base_table_style()
for i, row in df_reports_full.iterrows():
    bg = '#1D9E75' if row['status'] == 'Approved' else '#BA7517'
    report_style.append(('BACKGROUND', (3, i+1), (3, i+1), colors.HexColor(bg)))
    report_style.append(('TEXTCOLOR',  (3, i+1), (3, i+1), colors.white))
    report_style.append(('FONTNAME',   (3, i+1), (3, i+1), 'Helvetica-Bold'))
report_table.setStyle(TableStyle(report_style))
story.append(report_table)
story.append(Spacer(1, 12))
story.append(chart5_img)

doc.build(story)
print("   PDF report saved!")


# STEP 6 - FINAL SUMMARY

END_TIME = datetime.now()
duration = (END_TIME - START_TIME).seconds

print()
print("=" * 60)
print("   MASTER PIPELINE COMPLETE!")
print(f"   Finished : {END_TIME.strftime('%H:%M:%S')}")
print(f"   Duration : {duration} seconds")
print()
print("   Files saved to D:\\DojoWorks\\outputs\\")
print()
print("   master_chart1_region_sales.png    saved")
print("   master_chart2_monthly_trend.png   saved")
print("   master_chart3_top_employees.png   saved")
print("   master_chart4_client_revenue.png  saved")
print("   master_chart5_report_status.png   saved")
print("   master_dojoworks_report.xlsx      saved")
print("   master_dojoworks_report.pdf       saved")
print()
print(f"   Total Q1 Revenue : ${total_revenue:,.2f}")
print(f"   Top Region       : {top_region}")
print(f"   Top Employee     : {top_employee}")
print("=" * 60)

conn.close()