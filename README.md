# E-Commerce Sales Analysis using MySQL

## Project Overview
An intermediate-level SQL data analytics project using a fictional Indian e-commerce dataset. It explores sales performance, product trends, customer behavior, order status, and payment methods.

## Tools
- MySQL 8.0+
- MySQL Workbench

## Database Schema
- `customers`: customer profile and location
- `products`: product catalogue, category, price and stock
- `orders`: order date, customer and fulfillment status
- `order_items`: products, quantities and sale-time unit prices
- `payments`: payment method, status and transaction amount

Relationships:
- One customer can place many orders.
- One order can contain many order items.
- One product can appear in many order items.
- One order can have payment transaction records.

## Folder Structure
```text
Ecommerce-SQL-Project/
├── database/
│   └── 01_create_database_and_tables.sql
├── data/
│   └── 02_insert_sample_data.sql
├── queries/
│   ├── 03_basic_analysis.sql
│   ├── 04_joins_and_aggregations.sql
│   └── 05_subqueries_cte_window_functions.sql
├── analysis/
│   ├── 06_business_insights.sql
│   └── 07_create_view.sql
└── README.md
```

## Setup Instructions
1. Install MySQL Community Server and MySQL Workbench.
2. Open MySQL Workbench and connect to your local MySQL server.
3. Open `database/01_create_database_and_tables.sql`.
4. Execute the full script. It creates the `ecommerce_analytics` database and tables.
5. Open and execute `data/02_insert_sample_data.sql`.
6. Run the files in `queries/` to practice SQL.
7. Run `analysis/06_business_insights.sql` for business KPIs.
8. Run `analysis/07_create_view.sql` to create and test the reporting view.

Run scripts in the order above. The setup script drops and recreates the project tables, so do not rerun it after adding data you want to keep.

## Key SQL Concepts
- DDL and DML
- Primary keys, foreign keys and constraints
- Filtering, sorting and grouping
- Aggregate functions
- INNER JOIN and LEFT JOIN
- Subqueries and Common Table Expressions (CTEs)
- CASE expressions
- Window functions: `LAG`, `DENSE_RANK`, and cumulative `SUM`
- Views and indexes

## Business Definitions
For merchandise revenue, this project uses `quantity * unit_price` from order items and includes only orders with status `Delivered`. This avoids counting cancelled, returned, pending, processing or shipped orders as completed sales. Payment transaction amounts are analyzed separately because payment status and order status are different business concepts.

The sample data is fictional and intended for learning. It is not live company data.

## Suggested GitHub Repository Description
"An intermediate MySQL analytics project exploring e-commerce revenue, product performance, customer purchasing behavior, monthly sales trends, and payment insights using joins, CTEs, subqueries, and window functions."

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. Create a publicly reachable MySQL database (for example Aiven, Railway, or another managed MySQL provider).
3. Run `01_create_database_and_tables.sql` and `02_insert_sample_data.sql` in that database.
4. Open Streamlit Community Cloud and deploy the repository with `app.py` as the entrypoint.
5. With no MySQL secrets, the app automatically uses the project's built-in sample data.
6. To use MySQL instead, add a secrets section in TOML format:

```toml
[mysql]
host = "your-mysql-host"
port = 3306
database = "ecommerce_analytics"
user = "your-mysql-user"
password = "your-mysql-password"
```

Do not commit the real password or `.streamlit/secrets.toml`. The app will display a setup message until secrets are configured.
