import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # important  renders charts without showing them on screen
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, Image
from datetime import datetime


# SETUP

conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")
report_date = datetime.now().strftime("%B %d, %Y")
output_path = r"D:\DojoWorks\outputs\dojoworks_q1_2026_full_report.pdf"

print("=" * 60)
print("   DOJOWORKS  2026 FULL REPORT WITH CHARTS")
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
           SUM(sales.amount) as total_sales
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    GROUP BY employees.name
    ORDER BY total_sales DESC
""", conn)

df_monthly = pd.read_sql_query("""
    SELECT sale_date, amount
    FROM sales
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

df_client_revenue = pd.read_sql_query("""
    SELECT employees.region, SUM(clients.revenue) as total_revenue
    FROM clients
    INNER JOIN employees ON clients.account_manager_id = employees.id
    GROUP BY employees.region
    ORDER BY total_revenue DESC
""", conn)

# process monthly data
df_monthly['sale_date'] = pd.to_datetime(df_monthly['sale_date'])
df_monthly['month'] = df_monthly['sale_date'].dt.strftime('%b %Y')
df_monthly['month_order'] = df_monthly['sale_date'].dt.to_period('M')
month_order = df_monthly.groupby('month')['month_order'].min().sort_values()
df_monthly_grouped = df_monthly.groupby('month')['amount'].sum().reset_index()
df_monthly_grouped = df_monthly_grouped.set_index('month').loc[month_order.index].reset_index()

# key metrics
total_revenue      = df_region_sales['total_sales'].sum()
top_region         = df_region_sales.iloc[0]['region']
top_region_sales   = df_region_sales.iloc[0]['total_sales']
top_employee       = df_top_employees.iloc[0]['name']
top_employee_sales = df_top_employees.iloc[0]['total_sales']
low_region         = df_region_sales.iloc[-1]['region']
low_region_sales   = df_region_sales.iloc[-1]['total_sales']

print("   Data extracted successfully!")


# STEP 2  CHART HELPER FUNCTION

def chart_to_image(fig, width=15*cm, height=8*cm):
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close(fig)
    return Image(buf, width=width, height=height)

print("\n[Step 2] Generating charts...")

# Chart 1 total sales per region
fig, ax = plt.subplots(figsize=(8, 4))
chart_colors = ['#378ADD', '#1D9E75', '#BA7517', '#D4537E']
bars = ax.bar(df_region_sales['region'], df_region_sales['total_sales'], color=chart_colors)
ax.set_title('Total Sales per Region', fontweight='bold', pad=12)
ax.set_xlabel('Region')
ax.set_ylabel('Sales ($)')
for bar, value in zip(bars, df_region_sales['total_sales']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 200,
            f"${value:,.0f}", ha='center', fontsize=9)
plt.tight_layout()
chart1 = chart_to_image(fig)
print("   Chart 1 done!")

# Chart 2  monthly trend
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
chart2 = chart_to_image(fig)
print("   Chart 2 done!")

# Chart 3  top employees horizontal bar
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(df_top_employees['name'], df_top_employees['total_sales'], color='#1D9E75')
ax.set_title('Top Employees by Total Sales', fontweight='bold', pad=12)
ax.set_xlabel('Total Sales ($)')
for i, value in enumerate(df_top_employees['total_sales']):
    ax.text(value + 100, i, f"${value:,.0f}", va='center', fontsize=9)
plt.tight_layout()
chart3 = chart_to_image(fig)
print("   Chart 3 done!")

# Chart 4  client revenue per region
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(df_client_revenue['region'], df_client_revenue['total_revenue'], color='#BA7517')
ax.set_title('Client Revenue per Region', fontweight='bold', pad=12)
ax.set_xlabel('Region')
ax.set_ylabel('Revenue ($)')
for i, value in enumerate(df_client_revenue['total_revenue']):
    ax.text(i, value + 500, f"${value:,.0f}", ha='center', fontsize=9)
plt.tight_layout()
chart4 = chart_to_image(fig)
print("   Chart 4 done!")

# Chart 5 report status pie
df_report_status = df_reports.groupby('status').size().reset_index(name='total')
fig, ax = plt.subplots(figsize=(6, 4))
ax.pie(df_report_status['total'],
       labels=df_report_status['status'],
       colors=['#1D9E75', '#BA7517'],
       autopct='%1.1f%%',
       startangle=90)
ax.set_title('Report Submission Status', fontweight='bold', pad=12)
plt.tight_layout()
chart5 = chart_to_image(fig, width=10*cm, height=8*cm)
print("   Chart 5 done!")


# STEP 3 DEFINE STYLES

doc = SimpleDocTemplate(
    output_path, pagesize=A4,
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
        ('BACKGROUND',    (0, 0), (-1, 0),  colors.HexColor('#1D9E75')),
        ('TEXTCOLOR',     (0, 0), (-1, 0),  colors.white),
        ('FONTNAME',      (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0, 0), (-1, 0),  10),
        ('ALIGN',         (0, 0), (-1, 0),  'CENTER'),
        ('FONTNAME',      (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',      (0, 1), (-1, -1), 9),
        ('GRID',          (0, 0), (-1, -1), 0.5, colors.HexColor('#D3D1C7')),
        ('ROWBACKGROUNDS',(0, 1), (-1, -1),
         [colors.HexColor('#F1EFE8'), colors.white]),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]


# STEP 4  BUILD PDF CONTENT

print("\n[Step 3] Building PDF content...")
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
    ('Total  Revenue',           f"${total_revenue:,.2f}"),
    ('Total Transactions',         str(df_region_sales['transactions'].sum())),
    ('Top Performing Region',      f"{top_region} - ${top_region_sales:,.2f}"),
    ('Lowest Performing Region',   f"{low_region} - ${low_region_sales:,.2f}"),
    ('Top Sales Employee',         f"{top_employee} - ${top_employee_sales:,.2f}"),
    ('Total Clients',              str(len(df_clients))),
    ('Approved Reports',           str(len(df_reports[df_reports['status'] == 'Approved']))),
    ('Pending Reports',            str(len(df_reports[df_reports['status'] == 'Pending']))),
]
summary_data = [['Metric', 'Value']] + \
    [[Paragraph(k, metric_label), Paragraph(v, body_style)]
     for k, v in summary_items]
summary_table = Table(summary_data, colWidths=[8*cm, 9*cm])
summary_table.setStyle(TableStyle(base_table_style()))
story.append(summary_table)
story.append(Spacer(1, 12))

# recommendation
story.append(Paragraph('Recommendation', section_style))
story.append(Paragraph(
    f"Focus Q2 resources on <b>{low_region}</b> region to close the performance gap. "
    f"Replicate <b>{top_region}</b> strategies globally. "
    f"Follow up on <b>{len(df_reports[df_reports['status'] == 'Pending'])}</b> "
    f"pending report submissions immediately.",
    body_style
))

# regional sales + chart
story.append(Paragraph('Regional Sales', section_style))
region_data = [['Region', 'Total Sales', 'Transactions']]
for _, row in df_region_sales.iterrows():
    region_data.append([
        row['region'],
        f"${row['total_sales']:,.2f}",
        str(row['transactions'])
    ])
region_table = Table(region_data, colWidths=[6*cm, 6*cm, 5*cm])
region_table.setStyle(TableStyle(base_table_style()))
story.append(region_table)
story.append(Spacer(1, 12))
story.append(chart1)
story.append(Spacer(1, 12))

# monthly trend + chart
story.append(Paragraph('Monthly Sales Trend', section_style))
story.append(chart2)
story.append(Spacer(1, 12))

# employee performance + chart
story.append(Paragraph('Employee Performance', section_style))
emp_data = [['Name', 'Region', 'Department', 'Total Sales']]
for _, row in df_top_employees.iterrows():
    emp_data.append([
        row['name'], row['region'],
        row['department'], f"${row['total_sales']:,.2f}"
    ])
emp_table = Table(emp_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
emp_table.setStyle(TableStyle(base_table_style()))
story.append(emp_table)
story.append(Spacer(1, 12))
story.append(chart3)
story.append(Spacer(1, 12))

# client overview + chart
story.append(Paragraph('Client Overview', section_style))
client_data = [['Client', 'Country', 'Revenue', 'Account Manager']]
for _, row in df_clients.iterrows():
    client_data.append([
        row['client'], row['country'],
        f"${row['revenue']:,.2f}", row['account_manager']
    ])
client_table = Table(client_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
client_table.setStyle(TableStyle(base_table_style()))
story.append(client_table)
story.append(Spacer(1, 12))
story.append(chart4)
story.append(Spacer(1, 12))

# report submissions + chart
story.append(Paragraph('Report Submissions', section_style))
report_data = [['Employee', 'Region', 'Report Date', 'Status']]
for _, row in df_reports.iterrows():
    report_data.append([
        row['name'], row['region'],
        row['report_date'], row['status']
    ])
report_table = Table(report_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
report_style = base_table_style()
for i, row in df_reports.iterrows():
    bg = '#1D9E75' if row['status'] == 'Approved' else '#BA7517'
    report_style.append(('BACKGROUND', (3, i+1), (3, i+1), colors.HexColor(bg)))
    report_style.append(('TEXTCOLOR',  (3, i+1), (3, i+1), colors.white))
    report_style.append(('FONTNAME',   (3, i+1), (3, i+1), 'Helvetica-Bold'))
report_table.setStyle(TableStyle(report_style))
story.append(report_table)
story.append(Spacer(1, 12))
story.append(chart5)


# STEP 5  SAVE PDF

doc.build(story)
conn.close()

print()
print("=" * 60)
print("   FULL REPORT WITH CHARTS COMPLETE!")
print(f"   Saved to: {output_path}")
print("=" * 60)