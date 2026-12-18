import datetime
import re
import sqlite3
from pathlib import Path

import mysql.connector
import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="E-Commerce Sales Analysis",
    page_icon=":shopping_trolley:",
    layout="wide",
)


def get_database_config():
    try:
        return dict(st.secrets["mysql"])
    except (KeyError, FileNotFoundError):
        return None


@st.cache_resource
def get_connection():
    config = get_database_config()
    if config is not None:
        return mysql.connector.connect(
            host=config["host"],
            port=int(config.get("port", 3306)),
            database=config["database"],
            user=config["user"],
            password=config["password"],
        )

    connection = sqlite3.connect(":memory:", check_same_thread=False)
    project_root = Path(__file__).resolve().parent

    schema_sql = (project_root / "01_create_database_and_tables.sql").read_text()
    schema_sql = re.sub(r"^CREATE DATABASE.*$", "", schema_sql, flags=re.MULTILINE)
    schema_sql = re.sub(r"^USE .*;$", "", schema_sql, flags=re.MULTILINE)
    schema_sql = re.sub(
        r"\bINT\s+AUTO_INCREMENT\s+PRIMARY\s+KEY\b",
        "INTEGER PRIMARY KEY",
        schema_sql,
    )
    schema_sql = re.sub(r"ENUM\([^)]*\)", "VARCHAR", schema_sql)
    connection.executescript(schema_sql)

    sample_sql = (project_root / "02_insert_sample_data.sql").read_text()
    sample_sql = re.sub(r"^USE .*;$", "", sample_sql, flags=re.MULTILINE)
    connection.executescript(sample_sql)
    return connection


@st.cache_data(ttl=300)
def run_query(query, params=None):
    connection = get_connection()
    if get_database_config() is None:
        sqlite_query = query.replace("%s", "?")
        sqlite_query = sqlite_query.replace(
            "DATE_FORMAT(o.order_date, '%%Y-%%m')",
            "strftime('%Y-%m', o.order_date)",
        )
        sqlite_query = sqlite_query.replace(
            "DATE_FORMAT(o.order_date, '%%Y-%%m')",
            "strftime('%Y-%m', o.order_date)",
        )
        return pd.read_sql_query(sqlite_query, connection, params=params)

    try:
        return pd.read_sql(query, connection, params=params)
    except mysql.connector.Error:
        connection.reconnect()
        return pd.read_sql(query, connection, params=params)


def money(value):
    return f"₹{float(value):,.2f}"


st.title("E-Commerce Sales Analysis")

config = get_database_config()
demo_mode = config is None
if demo_mode:
    st.info("Demo mode: displaying the project's built-in sample data.")

try:
    bounds = run_query(
        "SELECT MIN(order_date) AS first_date, MAX(order_date) AS last_date FROM orders"
    )
    first_date = pd.to_datetime(bounds.loc[0, "first_date"]).date()
    last_date = pd.to_datetime(bounds.loc[0, "last_date"]).date()

    st.sidebar.header("Filters")
    start_date, end_date = st.sidebar.date_input(
        "Order date range",
        value=(first_date, last_date),
        min_value=first_date,
        max_value=last_date,
    )

    if isinstance(start_date, datetime.date):
        start_date = start_date.isoformat()
        end_date = end_date.isoformat()

    revenue_df = run_query(
        """
        SELECT COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS revenue
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        WHERE o.order_status = 'Delivered'
          AND o.order_date BETWEEN %s AND %s
        """,
        (start_date, end_date),
    )

    order_df = run_query(
        """
        SELECT COUNT(*) AS order_count
        FROM orders
        WHERE order_date BETWEEN %s AND %s
        """,
        (start_date, end_date),
    )

    customer_df = run_query(
        """
        SELECT COUNT(DISTINCT customer_id) AS customer_count
        FROM orders
        WHERE order_date BETWEEN %s AND %s
        """,
        (start_date, end_date),
    )

    revenue = float(revenue_df.loc[0, "revenue"])
    order_count = int(order_df.loc[0, "order_count"])
    customer_count = int(customer_df.loc[0, "customer_count"])

    metric_left, metric_middle, metric_right = st.columns(3)
    metric_left.metric("Delivered Revenue", money(revenue))
    metric_middle.metric("Orders", f"{order_count:,}")
    metric_right.metric("Customers", f"{customer_count:,}")

    status_df = run_query(
        """
        SELECT order_status, COUNT(*) AS order_count
        FROM orders
        WHERE order_date BETWEEN %s AND %s
        GROUP BY order_status
        ORDER BY order_count DESC
        """,
        (start_date, end_date),
    )

    monthly_df = run_query(
        """
        SELECT DATE_FORMAT(o.order_date, '%%Y-%%m') AS month,
               COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS revenue
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        WHERE o.order_status = 'Delivered'
          AND o.order_date BETWEEN %s AND %s
        GROUP BY DATE_FORMAT(o.order_date, '%%Y-%%m')
        ORDER BY month
        """,
        (start_date, end_date),
    )

    payments = run_query(
        """
        SELECT payment_method,
               COUNT(*) AS transactions,
               COALESCE(SUM(CASE WHEN payment_status = 'Paid' THEN amount ELSE 0 END), 0) AS paid_amount
        FROM payments
        WHERE payment_date BETWEEN %s AND %s
        GROUP BY payment_method
        ORDER BY paid_amount DESC
        """,
        (start_date, end_date),
    )

    left, right = st.columns(2)
    with left:
        st.subheader("Revenue by Month")
        if not monthly_df.empty:
            st.bar_chart(monthly_df.set_index("month")["revenue"])
        else:
            st.info("No delivered revenue in the selected date range.")

    with right:
        st.subheader("Orders by Status")
        if not status_df.empty:
            st.bar_chart(status_df.set_index("order_status")["order_count"])
        else:
            st.info("No order-status data available.")

    st.subheader("Payments by Method")
    if not payments.empty:
        payments["transactions"] = pd.to_numeric(
            payments["transactions"], errors="coerce"
        ).fillna(0)
        payments["paid_amount"] = pd.to_numeric(
            payments["paid_amount"], errors="coerce"
        ).fillna(0)

        display_payments = payments.copy()
        display_payments["paid_amount"] = display_payments["paid_amount"].apply(money)
        st.dataframe(
            display_payments,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No payment data available.")

    st.caption(
        "Revenue is calculated as quantity × sale-time unit price "
        "for Delivered orders only. Payment totals include Paid transactions separately."
    )

except (mysql.connector.Error, sqlite3.Error) as error:
    st.error("Could not connect to the database or run the dashboard queries.")
    st.code(str(error))

