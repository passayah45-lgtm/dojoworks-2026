import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from datetime import datetime
print("*" * 60)
# SETUP
conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")
report_date = datetime.now().strftime("%B %d, %Y")
print("=" * 60)
print("   DOJOWORKS Q1 2026 PERFORMANCE REPORT")
print(f"   Generated: {report_date}")
print("-" * 60)

# STEP 1: EXTRACT DATA WITH SQL

print("\n[Step 1] Extracting data from DojoWorks database...")

# total sales per region
df_region_sales = pd.read_sql_query("""
    SELECT region, SUM(amount) as total_sales, COUNT(*) as transactions
    FROM sales
    GROUP BY region
    ORDER BY total_sales DESC
""", conn)

# top employees
df_top_employees = pd.read_sql_query("""
    SELECT employees.name, employees.region, SUM(sales.amount) as total_sales
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    GROUP BY employees.name
    ORDER BY total_sales DESC
""", conn)

# monthly trend
df_monthly = pd.read_sql_query("""
    SELECT sale_date, amount
    FROM sales
""", conn)

# report submission status
df_reports = pd.read_sql_query("""
    SELECT status, COUNT(*) as total
    FROM reports
    GROUP BY status
""", conn)

# client revenue per region
df_client_revenue = pd.read_sql_query("""
    SELECT employees.region, SUM(clients.revenue) as total_revenue
    FROM clients
    INNER JOIN employees ON clients.account_manager_id = employees.id
    GROUP BY employees.region
    ORDER BY total_revenue DESC
""", conn)

print("   Data extracted successfully!")
print("*" * 60)

# STEP 2: TRANSFORM DATA WITH PANDAS

print("\n[Step 2] Transforming data with Pandas...")

# process monthly trend
df_monthly['sale_date'] = pd.to_datetime(df_monthly['sale_date'])
df_monthly['month'] = df_monthly['sale_date'].dt.strftime('%b %Y')
df_monthly['month_order'] = df_monthly['sale_date'].dt.to_period('M')
month_order = df_monthly.groupby('month')['month_order'].min().sort_values()
df_monthly_grouped = df_monthly.groupby('month')['amount'].sum().reset_index()
df_monthly_grouped = df_monthly_grouped.set_index('month').loc[month_order.index].reset_index()

# key metrics
total_revenue     = df_region_sales['total_sales'].sum()
top_region        = df_region_sales.iloc[0]['region']
top_region_sales  = df_region_sales.iloc[0]['total_sales']
top_employee      = df_top_employees.iloc[0]['name']
top_employee_sales = df_top_employees.iloc[0]['total_sales']
low_region        = df_region_sales.iloc[-1]['region']
low_region_sales  = df_region_sales.iloc[-1]['total_sales']
approved_reports  = df_reports[df_reports['status'] == 'Approved']['total'].values[0]
pending_reports   = df_reports[df_reports['status'] == 'Pending']['total'].values[0]

print("   Data transformed successfully!")

# STEP 3: PRINT EXECUTIVE SUMMARY
print("*" * 60)
print("\n[Step 3] Generating executive summary...")
print()
print("=" * 60)
print("   EXECUTIVE SUMMARY  Q1 2026")
print("=" * 60)
print(f"""
1. OVERALL PERFORMANCE
   Total Q1 Revenue: ${total_revenue:,.2f}
   Total Transactions: {df_region_sales['transactions'].sum()}

2. TOP PERFORMING REGION
   {top_region} led all regions with ${top_region_sales:,.2f} in sales
   accounting for {(top_region_sales/total_revenue*100):.1f}% of total revenue.

3. UNDERPERFORMING REGION
   {low_region} recorded the lowest sales at ${low_region_sales:,.2f}
   representing only {(low_region_sales/total_revenue*100):.1f}% of total revenue.
   Recommend increasing sales team headcount in this region.

4. TOP EMPLOYEE
   {top_employee} was the highest performing sales rep
   with ${top_employee_sales:,.2f} in total sales this quarter.

5. REPORT COMPLIANCE
   {approved_reports} reports approved, {pending_reports} still pending.
   Follow up required on pending submissions.

6. RECOMMENDATION
   Focus Q2 resources on {low_region} region to close the
   performance gap. Replicate {top_region} strategies globally.
""")
print("*" * 60)

# STEP 4: GENERATE ALL CHARTS

print("\n[Step 4] Generating charts...")

fig = plt.figure(figsize=(16, 12))
fig.suptitle('DojoWorks Q1 2026 Performance Report', 
             fontsize=18, fontweight='bold', y=0.98)
gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.35)

# Chart 1: sales per region
ax1 = fig.add_subplot(gs[0, 0])
colors = ['#378ADD', '#1D9E75', '#BA7517', '#D4537E']
bars = ax1.bar(df_region_sales['region'], df_region_sales['total_sales'], color=colors)
ax1.set_title('Total Sales per Region', fontweight='bold')
ax1.set_xlabel('Region')
ax1.set_ylabel('Sales ($)')
for bar, value in zip(bars, df_region_sales['total_sales']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 200,
             f"${value:,.0f}", ha='center', fontsize=8)

# Chart 2: monthly trend
ax2 = fig.add_subplot(gs[0, 1])
ax2.plot(df_monthly_grouped['month'], df_monthly_grouped['amount'],
         marker='o', color='#378ADD', linewidth=2)
ax2.fill_between(range(len(df_monthly_grouped)), df_monthly_grouped['amount'],
                 alpha=0.1, color='#378ADD')
ax2.set_title('Monthly Sales Trend', fontweight='bold')
ax2.set_xlabel('Month')
ax2.set_ylabel('Sales ($)')
ax2.set_xticks(range(len(df_monthly_grouped)))
ax2.set_xticklabels(df_monthly_grouped['month'], rotation=15)

# Chart 3: revenue share pie
ax3 = fig.add_subplot(gs[0, 2])
ax3.pie(df_region_sales['total_sales'],
        labels=df_region_sales['region'],
        colors=colors,
        autopct='%1.1f%%',
        startangle=140)
ax3.set_title('Revenue Share per Region', fontweight='bold')

# Chart 4: top employees
ax4 = fig.add_subplot(gs[1, 0])
ax4.barh(df_top_employees['name'], df_top_employees['total_sales'], color='#1D9E75')
ax4.set_title('Top Employees by Sales', fontweight='bold')
ax4.set_xlabel('Total Sales ($)')
for i, value in enumerate(df_top_employees['total_sales']):
    ax4.text(value + 100, i, f"${value:,.0f}", va='center', fontsize=8)

# Chart 5: client revenue per region
ax5 = fig.add_subplot(gs[1, 1])
ax5.bar(df_client_revenue['region'], df_client_revenue['total_revenue'], color='#BA7517')
ax5.set_title('Client Revenue per Region', fontweight='bold')
ax5.set_xlabel('Region')
ax5.set_ylabel('Revenue ($)')
for i, value in enumerate(df_client_revenue['total_revenue']):
    ax5.text(i, value + 500, f"${value:,.0f}", ha='center', fontsize=8)

# Chart 6: report status
ax6 = fig.add_subplot(gs[1, 2])
ax6.pie(df_reports['total'],
        labels=df_reports['status'],
        colors=['#1D9E75', '#D4537E'],
        autopct='%1.1f%%',
        startangle=90)
ax6.set_title('Report Submission Status', fontweight='bold')

# save the full dashboard
plt.savefig(r"D:\DojoWorks\outputs\dojoworks_q1_2026_report.png", 
            dpi=150, bbox_inches='tight')
plt.show()
print("   Charts generated successfully!")
print("*" * 60)
# STEP 5 — SAVE SUMMARY DATA TO CSV

print("\n[Step 5] Saving report data to CSV...")

df_region_sales.to_csv(r"D:\DojoWorks\outputs\q1_region_sales.csv", index=False)
df_top_employees.to_csv(r"D:\DojoWorks\outputs\q1_top_employees.csv", index=False)
df_client_revenue.to_csv(r"D:\DojoWorks\outputs\q1_client_revenue.csv", index=False)

print("   CSV files saved successfully!")

conn.close()

print()
print("=" * 60)
print("   REPORT COMPLETE!")
print(f"   All files saved to D:\\DojoWorks\\outputs\\")
