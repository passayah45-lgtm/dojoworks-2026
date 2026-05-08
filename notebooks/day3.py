import sqlite3

conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")
cursor = conn.cursor()

# Query 1: INNER JOIN employees and sales
cursor.execute("""
    SELECT employees.name, sales.product, sales.amount, sales.region
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    ORDER BY sales.amount DESC
""")
print("Employee Sales (INNER JOIN):")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - ${row[2]:,.2f} - {row[3]}")

# Query 2: total sales per employee using JOIN
cursor.execute("""
    SELECT employees.name, employees.region, SUM(sales.amount) as total_sales
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    GROUP BY employees.name
    ORDER BY total_sales DESC
""")
print("\nTotal Sales per Employee:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - ${row[2]:,.2f}")

# Query 3: LEFT JOIN to find employees with no sales
cursor.execute("""
    SELECT employees.name, employees.region, sales.amount
    FROM employees
    LEFT JOIN sales ON employees.id = sales.employee_id
    WHERE sales.amount IS NULL
""")
print("\nEmployees with No Sales:")
print("-" * 60)
rows = cursor.fetchall()
if rows:
    for row in rows:
        print(f"{row[0]} - {row[1]}")
else:
    print("All employees have at least one sale!")

# Query 4 — JOIN 3 tables: employees, sales and clients
cursor.execute("""
    SELECT employees.name, clients.name as client_name, clients.country, clients.revenue
    FROM employees
    INNER JOIN clients ON employees.id = clients.account_manager_id
    ORDER BY clients.revenue DESC
""")
print("\nAccount Managers and Their Clients:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - {row[2]} - ${row[3]:,.2f}")
# Query 5: employee name with their department and total sales
cursor.execute("""
    SELECT employees.name, employees.department, SUM(sales.amount) as total_sales
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    GROUP BY employees.name, employees.department
    ORDER BY total_sales DESC
""")
print("\nEmployee Department vs Total Sales:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - ${row[2]:,.2f}")

# Query 6: all sales with employee name and region
cursor.execute("""
    SELECT sales.sale_date, employees.name, sales.product, sales.amount, sales.region
    FROM sales
    INNER JOIN employees ON sales.employee_id = employees.id
    ORDER BY sales.sale_date ASC
""")
print("\nAll Sales with Employee Details:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - {row[2]} - ${row[3]:,.2f} - {row[4]}")

# Query 7: clients with their account manager name and region
cursor.execute("""
    SELECT clients.name as client, clients.country, employees.name as manager, employees.region
    FROM clients
    INNER JOIN employees ON clients.account_manager_id = employees.id
    ORDER BY clients.revenue DESC
""")
print("\nClients with Account Managers:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - Manager: {row[2]} - {row[3]}")

# Query 8: total revenue per account manager
cursor.execute("""
    SELECT employees.name, COUNT(clients.id) as total_clients, SUM(clients.revenue) as total_revenue
    FROM employees
    INNER JOIN clients ON employees.id = clients.account_manager_id
    GROUP BY employees.name
    ORDER BY total_revenue DESC
""")
print("\nAccount Manager Revenue Summary:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} clients - ${row[2]:,.2f} revenue")

# Query 9: employees who submitted reports with status
cursor.execute("""
    SELECT employees.name, employees.region, reports.report_date, reports.status
    FROM employees
    INNER JOIN reports ON employees.id = reports.submitted_by
    ORDER BY reports.report_date ASC
""")
print("\nEmployees Report Submissions:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - {row[2]} - {row[3]}")

# Query 10: employees with no reports submitted (LEFT JOIN)
cursor.execute("""
    SELECT employees.name, employees.region, employees.department
    FROM employees
    LEFT JOIN reports ON employees.id = reports.submitted_by
    WHERE reports.id IS NULL
""")
print("\nEmployees Who Never Submitted a Report:")
print("-" * 60)
rows = cursor.fetchall()
if rows:
    for row in rows:
        print(f"{row[0]} - {row[1]} - {row[2]}")
else:
    print("All employees have submitted at least one report!")

# Query 11: top earning employee per region using JOIN
cursor.execute("""
    SELECT employees.region, employees.name, SUM(sales.amount) as total_sales
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    GROUP BY employees.region, employees.name
    ORDER BY employees.region, total_sales DESC
""")
print("\nTop Earners per Region:")
print("-" * 60)
current_region = None
for row in cursor.fetchall():
    if row[0] != current_region:
        current_region = row[0]
        print(f"\n  {row[0]}:")
    print(f"    {row[1]} - ${row[2]:,.2f}")

# Query 12: pending reports with employee details
cursor.execute("""
    SELECT employees.name, employees.region, reports.report_date, reports.status
    FROM reports
    INNER JOIN employees ON reports.submitted_by = employees.id
    WHERE reports.status = 'Pending'
    ORDER BY reports.report_date ASC
""")
print("\nPending Reports:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - {row[2]} - {row[3]}")

# Query 13: full picture: employee, their sales and their client
cursor.execute("""
    SELECT employees.name, SUM(sales.amount) as total_sales, 
           COUNT(clients.id) as total_clients,
           SUM(clients.revenue) as total_client_revenue
    FROM employees
    LEFT JOIN sales ON employees.id = sales.employee_id
    LEFT JOIN clients ON employees.id = clients.account_manager_id
    GROUP BY employees.name
    ORDER BY total_sales DESC
""")
print("\nFull Employee Performance Picture:")
print("-" * 60)
for row in cursor.fetchall():
    sales = f"${row[1]:,.2f}" if row[1] else "No sales"
    clients = row[2] if row[2] else 0
    revenue = f"${row[3]:,.2f}" if row[3] else "$0"
    print(f"{row[0]} - Sales: {sales} - Clients: {clients} - Client Revenue: {revenue}")

# Query 14: regions with both sales and approved reports
cursor.execute("""
    SELECT DISTINCT employees.region, 
           SUM(sales.amount) as total_sales,
           COUNT(reports.id) as approved_reports
    FROM employees
    INNER JOIN sales ON employees.id = sales.employee_id
    INNER JOIN reports ON employees.id = reports.submitted_by
    WHERE reports.status = 'Approved'
    GROUP BY employees.region
    ORDER BY total_sales DESC
""")
print("\nRegions with Sales and Approved Reports:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - Sales: ${row[1]:,.2f} - Approved Reports: {row[2]}")
# Query 15 — best selling product per region
cursor.execute("""
    SELECT region, product, SUM(amount) as total_sales
    FROM sales
    GROUP BY region, product
    ORDER BY region, total_sales DESC
""")
print("\nBest Selling Products per Region:")
print("-" * 60)
for row in cursor.fetchall():
    print(f"{row[0]} - {row[1]} - ${row[2]:,.2f}")



conn.close()