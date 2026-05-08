import sqlite3

conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")
cursor = conn.cursor()

# Query 1: count employees per region
cursor.execute("""
    SELECT region, COUNT(*) as total_employees
    FROM employees
    GROUP BY region
    ORDER BY total_employees DESC
""")
print("Employees per Region:")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} employees")

# Query 2: average salary per department
cursor.execute("""
    SELECT department, ROUND(AVG(salary), 2) as avg_salary
    FROM employees
    GROUP BY department
""")
print("\nAverage Salary per Department:")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]} - ${row[1]:,.2f}")

# Query 3: total sales amount per region
cursor.execute("""
    SELECT region, SUM(amount) as total_sales
    FROM sales
    GROUP BY region
    ORDER BY total_sales DESC
""")
print("\nTotal Sales per Region:")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]} - ${row[1]:,.2f}")

# Query 4: regions where total sales are above 20000
cursor.execute("""
    SELECT region, SUM(amount) as total_sales
    FROM sales
    GROUP BY region
    HAVING total_sales > 20000
    ORDER BY total_sales DESC
""")
print("\nHigh Performing Regions (sales > $20,000):")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]} - ${row[1]:,.2f}")

# Query 5: min and max salary in the company
cursor.execute("""
    SELECT 
        MIN(salary) as lowest_salary,
        MAX(salary) as highest_salary,
        ROUND(AVG(salary), 2) as avg_salary
    FROM employees
""")
print("\nCompany Salary Summary:")
print("-" * 40)
row = cursor.fetchone()
print(f"Lowest  - ${row[0]:,.2f}")
print(f"Highest - ${row[1]:,.2f}")
print(f"Average - ${row[2]:,.2f}")
# Query 6: Find the total number of sales transactions per product
cursor.execute("""
    SELECT product, COUNT(*) as total_transactions
    FROM sales
    GROUP BY product
    ORDER BY total_transactions DESC
""")
print("\nSales Transactions per Product:")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]} — {row[1]} transactions")
# Query 7: Find the highest single sale amount in the APAC region
cursor.execute("""
    SELECT product, MAX(amount) as highest_sale
    FROM sales
    WHERE region = 'APAC'
    GROUP BY product
    ORDER BY highest_sale DESC
""")
print("\nHighest Single Sale in APAC Region:")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]} - ${row[1]:,.2f}")
#Query 8: departments where average salary is above 75000
cursor.execute("""
    SELECT department, ROUND(AVG(salary), 2) as avg_salary
    FROM employees
    GROUP BY department
    HAVING AVG(salary) > 75000
    ORDER BY avg_salary DESC
""")
print("\nDepartments with Average Salary above $75,000:")
print("-" * 40)
for row in cursor.fetchall():
    print(f"{row[0]} - ${row[1]:,.2f}")


conn.close()
