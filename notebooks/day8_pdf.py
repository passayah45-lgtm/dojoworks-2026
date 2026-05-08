import sqlite3
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from datetime import datetime


# SETUP

conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")
report_date = datetime.now().strftime("%B %d, %Y")
output_path = r"D:\DojoWorks\outputs\dojoworks_q1_2026_report.pdf"

print("   DOJOWORKS Q1 2026  PDF REPORT")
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


# STEP 2  DEFINE STYLES

print("\n[Step 2] Building PDF...")

doc = SimpleDocTemplate(
    output_path,
    pagesize=A4,
    rightMargin=2*cm,
    leftMargin=2*cm,
    topMargin=2*cm,
    bottomMargin=2*cm
)

styles = getSampleStyleSheet()

# custom styles
title_style = ParagraphStyle(
    'Title', fontSize=20, fontName='Helvetica-Bold',
    textColor=colors.white, backColor=colors.HexColor('#378ADD'),
    alignment=1, spaceAfter=6, spaceBefore=6,
    leftIndent=-20, rightIndent=-20, borderPadding=12
    
)
brand_style = ParagraphStyle(
    'Brand', fontSize=13, fontName='Helvetica',
    textColor=colors.white, backColor=colors.HexColor('#0C447C'),
    alignment=1, spaceAfter=0, spaceBefore=0,
    leftIndent=-20, rightIndent=-20, borderPadding=8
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

# table styles
def base_table_style(has_header=True):
    style = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1D9E75')),
        ('TEXTCOLOR',  (0, 0), (-1, 0), colors.white),
        ('FONTNAME',   (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0, 0), (-1, 0), 10),
        ('ALIGN',      (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME',   (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE',   (0, 1), (-1, -1), 9),
        ('GRID',       (0, 0), (-1, -1), 0.5, colors.HexColor('#D3D1C7')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.HexColor('#F1EFE8'), colors.white]),
        ('VALIGN',     (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]
    return style


# STEP 3  BUILD PDF CONTENT

story = []

# cover title
story.append(Paragraph('DojoWorks', brand_style))
story.append(Paragraph('DojoWorks  2026 Performance Report', title_style))
story.append(Spacer(1, 20))
story.append(Paragraph(f'Generated: {report_date}', subtitle_style))
story.append(Spacer(1, 16))
story.append(HRFlowable(width="100%", thickness=1,
             color=colors.HexColor('#D3D1C7'), spaceAfter=16))

# executive summary section
story.append(Paragraph('Executive Summary', section_style))

summary_items = [
    ('Total Q1 Revenue',          f"${total_revenue:,.2f}"),
    ('Total Transactions',        str(df_region_sales['transactions'].sum())),
    ('Top Performing Region',     f"{top_region} - ${top_region_sales:,.2f}"),
    ('Lowest Performing Region',  f"{low_region} - ${low_region_sales:,.2f}"),
    ('Top Sales Employee',        f"{top_employee} - ${top_employee_sales:,.2f}"),
    ('Total Clients',             str(len(df_clients))),
    ('Approved Reports',          str(len(df_reports[df_reports['status'] == 'Approved']))),
    ('Pending Reports',           str(len(df_reports[df_reports['status'] == 'Pending']))),
]

summary_table_data = [['Metric', 'Value']] + \
    [[Paragraph(k, metric_label), Paragraph(v, body_style)] 
     for k, v in summary_items]

summary_table = Table(summary_table_data, colWidths=[8*cm, 9*cm])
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
story.append(Spacer(1, 12))

# regional sales section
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

# top employees section
story.append(Paragraph('Employee Performance', section_style))

emp_data = [['Name', 'Region', 'Department', 'Total Sales']]
for _, row in df_top_employees.iterrows():
    emp_data.append([
        row['name'],
        row['region'],
        row['department'],
        f"${row['total_sales']:,.2f}"
    ])

emp_table = Table(emp_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
emp_table.setStyle(TableStyle(base_table_style()))
story.append(emp_table)
story.append(Spacer(1, 12))

# clients section
story.append(Paragraph('Client Overview', section_style))

client_data = [['Client', 'Country', 'Revenue', 'Account Manager']]
for _, row in df_clients.iterrows():
    client_data.append([
        row['client'],
        row['country'],
        f"${row['revenue']:,.2f}",
        row['account_manager']
    ])

client_table = Table(client_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
client_table.setStyle(TableStyle(base_table_style()))
story.append(client_table)
story.append(Spacer(1, 12))

# reports section
story.append(Paragraph('Report Submissions', section_style))

report_data = [['Employee', 'Region', 'Report Date', 'Status']]
for _, row in df_reports.iterrows():
    status_color = colors.HexColor('#1D9E75') if row['status'] == 'Approved' \
                   else colors.HexColor('#BA7517')
    report_data.append([
        row['name'],
        row['region'],
        row['report_date'],
        row['status']
    ])

report_table = Table(report_data, colWidths=[5*cm, 4*cm, 4*cm, 4*cm])
report_style = base_table_style()

# color code status column
for i, row in df_reports.iterrows():
    bg = '#1D9E75' if row['status'] == 'Approved' else '#BA7517'
    report_style.append(
        ('BACKGROUND', (3, i+1), (3, i+1), colors.HexColor(bg))
    )
    report_style.append(
        ('TEXTCOLOR', (3, i+1), (3, i+1), colors.white)
    )
    report_style.append(
        ('FONTNAME', (3, i+1), (3, i+1), 'Helvetica-Bold')
    )

report_table.setStyle(TableStyle(report_style))
story.append(report_table)


# STEP 4  SAVE PDF

doc.build(story)
conn.close()

print()
print("=" * 60)
print("   PDF REPORT COMPLETE!")
print(f"   Saved to: {output_path}")
print("=" * 60)