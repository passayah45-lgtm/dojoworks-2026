import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# connect to DojoWorks database
conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")


# Chart 1: Total Sales per Region (Bar Chart)

df_sales = pd.read_sql_query("""
    SELECT region, SUM(amount) as total_sales
    FROM sales
    GROUP BY region
    ORDER BY total_sales DESC
""", conn)

plt.figure(figsize=(8, 5))
plt.bar(df_sales['region'], df_sales['total_sales'], color=['#378ADD', '#1D9E75', '#BA7517', '#D4537E'])
plt.title('DojoWorks  Total Sales per Region')
plt.xlabel('Region')
plt.ylabel('Total Sales ($)')
plt.xticks(rotation=0)

# add value labels on top of each bar
for i, value in enumerate(df_sales['total_sales']):
    plt.text(i, value + 200, f"${value:,.0f}", ha='center', fontsize=9)

plt.tight_layout()
plt.savefig(r"D:\DojoWorks\outputs\chart1_sales_per_region.png", dpi=150)
plt.show()
print("Chart 1 saved!")


# Chart 2: Monthly Sales Trend (Line Chart)

df_monthly = pd.read_sql_query("""
    SELECT sale_date, amount
    FROM sales
""", conn)

df_monthly['sale_date'] = pd.to_datetime(df_monthly['sale_date'])
df_monthly['month'] = df_monthly['sale_date'].dt.strftime('%b %Y')
df_monthly_grouped = df_monthly.groupby('month')['amount'].sum().reset_index()

# sort by date order
df_monthly['month_order'] = df_monthly['sale_date'].dt.to_period('M')
month_order = df_monthly.groupby('month')['month_order'].min().sort_values()
df_monthly_grouped = df_monthly_grouped.set_index('month').loc[month_order.index].reset_index()

plt.figure(figsize=(8, 5))
plt.plot(df_monthly_grouped['month'], df_monthly_grouped['amount'], 
         marker='o', color='#378ADD', linewidth=2, markersize=8)
plt.fill_between(df_monthly_grouped['month'], df_monthly_grouped['amount'], 
                 alpha=0.1, color='#378ADD')
plt.title('DojoWorks  Monthly Sales Trend')
plt.xlabel('Month')
plt.ylabel('Total Sales ($)')

# add value labels on each point
for i, row in df_monthly_grouped.iterrows():
    plt.text(i, row['amount'] + 500, f"${row['amount']:,.0f}", ha='center', fontsize=9)

plt.tight_layout()
plt.savefig(r"D:\DojoWorks\outputs\chart2_monthly_trend.png", dpi=150)
plt.show()
print("Chart 2 saved!")


# Chart 3: Revenue Share per Region (Pie Chart)

df_revenue = pd.read_sql_query("""
    SELECT region, SUM(amount) as total_sales
    FROM sales
    GROUP BY region
""", conn)

colors = ['#378ADD', '#1D9E75', '#BA7517', '#D4537E']
explode = (0.05, 0.05, 0.05, 0.05)

plt.figure(figsize=(7, 7))
plt.pie(df_revenue['total_sales'], 
        labels=df_revenue['region'],
        colors=colors,
        explode=explode,
        autopct='%1.1f%%',
        startangle=140)
plt.title('DojoWorks  Revenue Share per Region')
plt.tight_layout()
plt.savefig(r"D:\DojoWorks\outputs\chart3_revenue_share.png", dpi=150)
plt.show()
print("Chart 3 saved!")


# Chart 4: Top Employees by Sales (Horizontal Bar)

df_emp_sales = pd.read_sql_query("""
    SELECT employees.name, SUM(sales.amount) as total_sales
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    GROUP BY employees.name
    ORDER BY total_sales ASC
""", conn)

plt.figure(figsize=(8, 6))
plt.barh(df_emp_sales['name'], df_emp_sales['total_sales'], color='#1D9E75')
plt.title('DojoWorks  Top Employees by Total Sales')
plt.xlabel('Total Sales ($)')
plt.ylabel('Employee')

# add value labels at end of each bar
for i, value in enumerate(df_emp_sales['total_sales']):
    plt.text(value + 100, i, f"${value:,.0f}", va='center', fontsize=9)

plt.tight_layout()
plt.savefig(r"D:\DojoWorks\outputs\chart4_top_employees.png", dpi=150)
plt.show()
print("Chart 4 saved!")


# Chart 5 — Salary Distribution per Department (Box is not needed, use bar)
df_dept = pd.read_sql_query("""
    SELECT department, 
           ROUND(AVG(salary), 2) as avg_salary,
           MIN(salary) as min_salary,
           MAX(salary) as max_salary
    FROM employees
    GROUP BY department
""", conn)

x = range(len(df_dept['department']))
width = 0.25

plt.figure(figsize=(8, 5))
plt.bar([i - width for i in x], df_dept['min_salary'], width=width, label='Min Salary', color='#D4537E')
plt.bar(x, df_dept['avg_salary'], width=width, label='Avg Salary', color='#378ADD')
plt.bar([i + width for i in x], df_dept['max_salary'], width=width, label='Max Salary', color='#1D9E75')

plt.title('DojoWorks  Salary Summary per Department')
plt.xlabel('Department')
plt.ylabel('Salary ($)')
plt.xticks(list(x), df_dept['department'])
plt.legend()
plt.tight_layout()
plt.savefig(r"D:\DojoWorks\outputs\chart5_salary_summary.png", dpi=150)
plt.show()
print("Chart 5 saved!")

conn.close()
print("\nAll 5 charts saved to D:\\DojoWorks\\outputs\\")