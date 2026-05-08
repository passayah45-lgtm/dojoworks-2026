import sqlite3
import pandas as pd

# Connect to DojoWorks database
conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")

# Query 1: load employees into a DataFrame
df_employees = pd.read_sql_query("SELECT * FROM employees", conn)

print("Employees DataFrame:")
print("-" * 60)
print(df_employees)

# basic info about the DataFrame
print("\nDataFrame Info:")
print("-" * 60)
print(df_employees.info())

# basic statistics
print("\nBasic Statistics:")
print("-" * 60)
print(df_employees.describe())
# Query 2: load sales into a DataFrame
df_sales = pd.read_sql_query("SELECT * FROM sales", conn)

print("\nSales DataFrame:")
print("-" * 60)
print(df_sales)

# Query 3: filter only APAC employees
df_apac = df_employees[df_employees['region'] == 'APAC']

print("\nAPAC Employees:")
print("-" * 60)
print(df_apac)

# Query 4: select specific columns only
df_names = df_employees[['name', 'region', 'department']]

print("\nEmployees Name, Region and Department:")
print("-" * 60)
print(df_names)

# Query 5: sort employees by salary highest first
df_sorted = df_employees.sort_values('salary', ascending=False)

print("\nEmployees Sorted by Salary:")
print("-" * 60)
print(df_sorted[['name', 'department', 'salary']])

# Query 6: add a new column: salary in thousands
df_employees['salary_k'] = df_employees['salary'] / 1000

print("\nSalary in Thousands:")
print("-" * 60)
print(df_employees[['name', 'salary', 'salary_k']])

# Query 7: groupby region and count employees
df_region_count = df_employees.groupby('region')['name'].count().reset_index()
df_region_count.columns = ['region', 'total_employees']

print("\nEmployees per Region:")
print("-" * 60)
print(df_region_count.sort_values('total_employees', ascending=False))

# Query 8: groupby department and get average salary
df_dept_salary = df_employees.groupby('department')['salary'].mean().reset_index()
df_dept_salary.columns = ['department', 'avg_salary']
df_dept_salary['avg_salary'] = df_dept_salary['avg_salary'].round(2)

print("\nAverage Salary per Department:")
print("-" * 60)
print(df_dept_salary)

# Query 9: merge employees and sales DataFrames
df_merged = pd.merge(df_employees, df_sales, left_on='id', right_on='employee_id')

print("\nMerged Employees and Sales:")
print("-" * 60)
print(df_merged[['name', 'region_x', 'product', 'amount']])

# Query 10: total sales per employee using merged DataFrame
df_total_sales = df_merged.groupby('name')['amount'].sum().reset_index()
df_total_sales.columns = ['name', 'total_sales']
df_total_sales = df_total_sales.sort_values('total_sales', ascending=False)

print("\nTotal Sales per Employee:")
print("-" * 60)
print(df_total_sales)

#Query 11: Filter only Analytics department employees
df_Analytics = df_employees[df_employees['department'] == 'Analytics']

print("\nAnalytics Employees:")
print("-" * 60)
print(df_Analytics)

# Challenge 12: total sales per region using merged DataFrame
df_region_sales = df_merged.groupby('region_x')['amount'].sum().reset_index()
df_region_sales.columns = ['region', 'total_sales']
df_region_sales = df_region_sales.sort_values('total_sales', ascending=False)

print("\nTotal Sales per Region:")
print("-" * 60)
print(df_region_sales)
# Challenge 13: employee with the highest single sale
df_top_sale = df_sales.sort_values('amount', ascending=False).head(1)

print("\nHighest Single Sale:")
print("-" * 60)
print(df_top_sale[['employee_id', 'product', 'amount', 'region']])


conn.close()