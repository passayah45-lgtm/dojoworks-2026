import sqlite3

conn = sqlite3.connect(r"D:\DojoWorks\data\dojoworks.db")
cursor = conn.cursor()

# Query 1: all employees
cursor.execute("SELECT * FROM employees")
rows = cursor.fetchall()
print("DojoWorks Employees:")
print("-" * 60)
for row in rows:
    print(f"ID: {row[0]} | Name: {row[1]} | Region: {row[2]} | Dept: {row[3]}")

# Query 2: only name and region
cursor.execute("SELECT name, region FROM employees")
print("\n--- Only Name & Region ---")
for row in cursor.fetchall():
    print(f"{row[0]} — {row[1]}")

# Query 3: only APAC employees
cursor.execute("SELECT name, department FROM employees WHERE region = 'APAC'")
print("\n--- APAC Team Only ---")
for row in cursor.fetchall():
    print(f"{row[0]} — {row[1]}")

# Query 4: sort by salary highest first
cursor.execute("SELECT name, salary FROM employees ORDER BY salary DESC")
print("\n--- Highest Paid First ---")
for row in cursor.fetchall():
    print(f"{row[0]} — ${row[1]:,.0f}")

conn.close()