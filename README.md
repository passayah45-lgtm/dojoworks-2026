# DojoWorks Q1 2026 Data Analysis Project

## Overview
This project simulates the global team reporting workflow of DojoWorks,
a multinational company with sales teams across APAC, EMEA, LATAM and Africa.
The goal is to extract business insights from client datasets using SQL and Python,
and deliver a professional Q1 2026 performance report.

This project was built as part of the Techmicra Data Systems SQL and Python
Data Analysis program.

---

## Tools and Technologies
- Python 3.10
- SQL (SQLite)
- Pandas
- Matplotlib
- ReportLab (PDF generation)
- XlsxWriter (Excel generation)
- Jupyter Notebook
- VS Code

---

## Project Structure
---
D:\DojoWorks
├── data
│   ├── dojoworks.db               # main SQLite database
│   └── messy_clients.csv          # raw messy client data for cleaning
├── notebooks
│   ├── day1.py                    # Day 1  - SQL basics
│   ├── day2.py                    # Day 2  - aggregations
│   ├── day3.py                    # Day 3  - JOINs (15 queries)
│   ├── day4.py                    # Day 4  - Pandas DataFrames
│   ├── day5.py                    # Day 5  - data cleaning
│   ├── day6.py                    # Day 6  - Matplotlib charts
│   ├── day7.py                    # Day 7  - end to end report
│   ├── day8_excel.py              # Day 8  - Excel export
│   ├── day8_pdf.py                # Day 8  - PDF export
│   ├── day9.py                    # Day 9  - PDF with embedded charts
│   └── DojoWorks_Dashboard.ipynb  # Day 10 - Jupyter dashboard
├── outputs
│   ├── clean_clients.csv          # cleaned client data
│   ├── chart1_sales_per_region.png
│   ├── chart2_monthly_trend.png
│   ├── chart3_revenue_share.png
│   ├── chart4_top_employees.png
│   ├── chart5_salary_summary.png
│   ├── dojoworks_q1_2026_report.png
│   ├── dojoworks_q1_2026_report.xlsx
│   ├── dojoworks_q1_2026_report.pdf
│   ├── dojoworks_q1_2026_full_report.pdf
│   ├── q1_chart1_sales_per_region.png
│   ├── q1_chart2_monthly_trend.png
│   ├── q1_chart3_revenue_share.png
│   ├── q1_chart4_top_employees.png
│   ├── q1_chart5_client_revenue.png
│   ├── q1_chart6_report_status.png
│   ├── q1_region_sales.csv
│   ├── q1_top_employees.csv
│   ├── q1_client_revenue.csv
│   ├── master_chart1_region_sales.png
│   ├── master_chart2_monthly_trend.png
│   ├── master_chart3_top_employees.png
│   ├── master_chart4_client_revenue.png
│   ├── master_chart5_report_status.png
│   ├── master_dojoworks_report.xlsx
│   └── master_dojoworks_report.pdf
├── setup
│   ├── setup_db.py                # creates database with sample data
│   └── create_messy_data.py       # creates messy CSV for cleaning
├── master.py                      # runs entire pipeline in one command
└── README.md                      # this file
## Database Schema
The DojoWorks database contains 4 tables:

### employees
| Column     | Type    | Description                  |
|------------|---------|------------------------------|
| id         | INTEGER | unique employee ID            |
| name       | TEXT    | full name                     |
| region     | TEXT    | APAC, EMEA, LATAM, Africa     |
| department | TEXT    | Sales or Analytics            |
| salary     | REAL    | annual salary                 |
| hire_date  | TEXT    | date of hire                  |

### sales
| Column      | Type    | Description                  |
|-------------|---------|------------------------------|
| id          | INTEGER | unique sale ID                |
| employee_id | INTEGER | links to employees.id         |
| product     | TEXT    | product sold                  |
| amount      | REAL    | sale amount                   |
| sale_date   | TEXT    | date of sale                  |
| region      | TEXT    | region of sale                |

### clients
| Column             | Type    | Description                  |
|--------------------|---------|------------------------------|
| id                 | INTEGER | unique client ID              |
| name               | TEXT    | client company name           |
| country            | TEXT    | country                       |
| account_manager_id | INTEGER | links to employees.id         |
| revenue            | REAL    | client revenue                |

### reports
| Column       | Type    | Description                  |
|--------------|---------|------------------------------|
| id           | INTEGER | unique report ID              |
| submitted_by | INTEGER | links to employees.id         |
| region       | TEXT    | region of report              |
| report_date  | TEXT    | date submitted                |
| status       | TEXT    | Approved or Pending           |

---

## How to Run

### ### Step 1 Install required libraries
pip install pandas matplotlib jupyter ipykernel openpyxl xlsxwriter reportlab pillow
### Step 2  Setup the database
python setup/setup_db.py
python setup/create_messy_data.py
### Step 3  Run the full pipeline in one command
python master.py

This will automatically:
- check the database connection
- extract all data using SQL queries
- clean and transform data with Pandas
- generate 5 professional charts with Matplotlib
- produce an Excel report with 5 sheets and embedded charts
- produce a PDF report with tables and charts
- print the executive summary with key metrics
- save all outputs to the outputs folder

### Step 4  Open the Jupyter Dashboard
jupyter notebook
Then open `notebooks/DojoWorks_Dashboard.ipynb`

---

## Daily Learning Progress

| Day | Topic                        | File                      | Status |
|-----|------------------------------|---------------------------|--------|
| 1   | SQL basics                   | notebooks/day1.py         | done   |
| 2   | Aggregations                 | notebooks/day2.py         | done   |
| 3   | JOINs - 15 queries           | notebooks/day3.py         | done   |
| 4   | Pandas DataFrames            | notebooks/day4.py         | done   |
| 5   | Data cleaning                | notebooks/day5.py         | done   |
| 6   | Matplotlib charts            | notebooks/day6.py         | done   |
| 7   | End to end report            | notebooks/day7.py         | done   |
| 8   | Excel and PDF export         | notebooks/day8_excel.py   | done   |
| 9   | PDF with embedded charts     | notebooks/day9.py         | done   |
| 10  | Jupyter dashboard            | DojoWorks_Dashboard.ipynb | done   |
| 11  | Master automation pipeline   | master.py                 | done   |
| 12  | README and portfolio         | README.md                 | done   |

---

## SQL Skills Demonstrated

```sql
-- basics
SELECT, FROM, WHERE, ORDER BY, LIMIT

-- aggregations
COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING

-- joins
INNER JOIN, LEFT JOIN across 3 tables

-- advanced
Subqueries, CTEs, Window Functions (LAG, RANK)
ROUND, DISTINCT, aliases
```

---

## Python Skills Demonstrated

```python
# pandas
pd.read_sql_query()       # load SQL results into DataFrame
pd.read_csv()             # load CSV files
pd.merge()                # join DataFrames
df.groupby().agg()        # group and aggregate
df.sort_values()          # sort data
df.dropna()               # remove missing values
df.fillna()               # fill missing values
df.drop_duplicates()      # remove duplicate rows
df.str.title()            # fix text casing
df.rename()               # rename columns
df.to_csv()               # export to CSV

# matplotlib
plt.bar()                 # bar charts
plt.barh()                # horizontal bar charts
plt.plot()                # line charts
plt.pie()                 # pie charts
plt.subplots()            # multiple charts
plt.savefig()             # save as PNG

# reportlab
SimpleDocTemplate         # PDF document
Paragraph, Table          # PDF elements
TableStyle                # PDF table styling
Image                     # embed charts in PDF

# xlsxwriter
add_worksheet()           # create Excel sheets
add_format()              # style cells
insert_image()            # embed charts in Excel
```

---

## Key Findings  Q1 2026

| Metric                   | Value          |
|--------------------------|----------------|
| Total Q1 Revenue         | $137,000.00    |
| Total Transactions       | 15             |
| Top Performing Region    | APAC           |
| Lowest Performing Region | LATAM          |
| Top Sales Employee       | Chloe Dupont   |
| Total Clients            | 10             |
| Approved Reports         | 8              |
| Pending Reports          | 2              |

### Regional Breakdown

| Region | Total Sales  | Share  |
|--------|-------------|--------|
| APAC   | $55,000.00  | 40.1%  |
| EMEA   | $53,500.00  | 39.1%  |
| Africa | $15,000.00  | 10.9%  |
| LATAM  | $13,500.00  | 9.9%   |

### Recommendations
1. Focus Q2 resources on LATAM region to close the performance gap
2. Replicate APAC sales strategies across other regions
3. Follow up immediately on 2 pending report submissions
4. Consider expanding Africa team headcount given growth potential

---

## Outputs Delivered

| File                             | Type  | Description                    |
|----------------------------------|-------|--------------------------------|
| master_dojoworks_report.xlsx     | Excel | 5 sheet report with charts     |
| master_dojoworks_report.pdf      | PDF   | full report with embedded charts|
| dojoworks_q1_2026_full_report.pdf| PDF   | detailed report with charts    |
| master_chart1_region_sales.png   | PNG   | regional sales bar chart       |
| master_chart2_monthly_trend.png  | PNG   | monthly trend line chart       |
| master_chart3_top_employees.png  | PNG   | top employees bar chart        |
| master_chart4_client_revenue.png | PNG   | client revenue bar chart       |
| master_chart5_report_status.png  | PNG   | report status pie chart        |
| clean_clients.csv                | CSV   | cleaned client dataset         |
| q1_region_sales.csv              | CSV   | regional sales summary         |
| q1_top_employees.csv             | CSV   | employee performance summary   |
| q1_client_revenue.csv            | CSV   | client revenue summary         |

---

## Author

| Field    | Details                          |
|----------|----------------------------------|
| Name     | Issa TOURE                        |
| Program  | SQL and Python Data Analysis     |
| Provider | DojoWorks'           |
| Date     | May 2026                         |
| Deadline | May 30, 2026                     |