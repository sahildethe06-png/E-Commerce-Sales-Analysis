import datetime
import re
import sqlite3
from pathlib import Path

import mysql.connector
import pandas as pd
import streamlit as st
import altair as alt


st.set_page_config(
    page_title="E-Commerce Sales Analysis",
    page_icon="🛒",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #f6f8fb;
    }

    [data-testid="stSidebar"] {
        background: #111827;
    }

    [data-testid="stSidebar"] * {
        color: #f9fafb;
    }

    [data-testid="stSidebar"] [data-baseweb="input"] *,
    [data-testid="stSidebar"] [data-baseweb="calendar"] * {
        color: #111827;
    }

    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e9edf5;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 6px 18px rgba(31, 41, 55, 0.055);
    }

    [data-testid="stMetricLabel"] {
        color: #6b7280;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #111827;
        font-size: 30px;
        font-weight: 700;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #e9edf5;
        border-radius: 12px;
        overflow: hidden;
    }

    .dashboard-header {
        background: linear-gradient(120deg, #172554 0%, #1d4ed8 55%, #7c3aed 100%);
        color: white;
        border-radius: 16px;
        padding: 28px 32px;
        margin-bottom: 22px;
        box-shadow: 0 12px 28px rgba(37, 99, 235, 0.18);
    }

    .dashboard-header h1 {
        margin: 0;
        font-size: 34px;
        font-weight: 700;
    }

    .dashboard-header p {
        margin: 8px 0 0;
        color: #dbeafe;
        font-size: 15px;
    }

    .section-card {
        background: #ffffff;
        border: 1px solid #e9edf5;
        border-radius: 14px;
        padding: 18px 18px 8px;
        box-shadow: 0 6px 18px rgba(31, 41, 55, 0.055);
        margin-bottom: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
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


st.markdown(
    """
    <div class="dashboard-header">
        <h1>E-Commerce Sales Analysis</h1>
        <p>Revenue, customer activity and payment performance at a glance</p>
    </div>
    """,
    unsafe_allow_html=True,
)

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

    st.sidebar.markdown("## 📊 Dashboard Controls")
    st.sidebar.caption("Refine the reporting period")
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

    aov_df = run_query(
        """
        SELECT COALESCE(
            SUM(oi.quantity * oi.unit_price) / NULLIF(COUNT(DISTINCT o.order_id), 0),
            0
        ) AS average_order_value
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        WHERE o.order_status = 'Delivered'
          AND o.order_date BETWEEN %s AND %s
        """,
        (start_date, end_date),
    )

    revenue = float(revenue_df.loc[0, "revenue"])
    order_count = int(order_df.loc[0, "order_count"])
    customer_count = int(customer_df.loc[0, "customer_count"])
    average_order_value = float(aov_df.loc[0, "average_order_value"])

    metric_left, metric_middle, metric_right, metric_fourth = st.columns(4)
    metric_left.metric("Delivered Revenue", money(revenue))
    metric_middle.metric("Orders", f"{order_count:,}")
    metric_right.metric("Customers", f"{customer_count:,}")
    metric_fourth.metric("Average Order Value", money(average_order_value))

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

    left, right = st.columns([1.55, 1], gap="medium")
    with left:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Revenue Trend")
        if not monthly_df.empty:
            monthly_df["revenue"] = pd.to_numeric(monthly_df["revenue"], errors="coerce")
            revenue_chart = (
                alt.Chart(monthly_df)
                .mark_area(
                    line={"color": "#2563eb", "strokeWidth": 3},
                    color=alt.Gradient(
                        gradient="linear",
                        stops=[
                            alt.GradientStop(color="#93c5fd", offset=0),
                            alt.GradientStop(color="#ffffff", offset=1),
                        ],
                    ),
                    opacity=0.75,
                )
                .encode(
                    x=alt.X("month:N", title="Month", axis=alt.Axis(labelAngle=-35)),
                    y=alt.Y("revenue:Q", title="Revenue (₹)", axis=alt.Axis(format="~s")),
                    tooltip=[
                        alt.Tooltip("month:N", title="Month"),
                        alt.Tooltip("revenue:Q", title="Revenue", format=",.2f"),
                    ],
                )
                .properties(height=300)
                .configure_view(stroke=None)
            )
            st.altair_chart(revenue_chart, use_container_width=True)
        else:
            st.info("No delivered revenue in the selected date range.")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Orders by Status")
        if not status_df.empty:
            status_df["order_count"] = pd.to_numeric(
                status_df["order_count"], errors="coerce"
            ).fillna(0)
            status_chart = (
                alt.Chart(status_df)
                .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
                .encode(
                    x=alt.X("order_status:N", title=None, sort="-y"),
                    y=alt.Y("order_count:Q", title="Orders"),
                    color=alt.Color(
                        "order_status:N",
                        scale=alt.Scale(
                            range=["#2563eb", "#7c3aed", "#06b6d4", "#f59e0b", "#ef4444"]
                        ),
                        legend=None,
                    ),
                    tooltip=[
                        alt.Tooltip("order_status:N", title="Status"),
                        alt.Tooltip("order_count:Q", title="Orders"),
                    ],
                )
                .properties(height=300)
                .configure_view(stroke=None)
            )
            st.altair_chart(status_chart, use_container_width=True)
        else:
            st.info("No order-status data available.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Payment Performance")
    if not payments.empty:
        payments["transactions"] = pd.to_numeric(
            payments["transactions"], errors="coerce"
        ).fillna(0)
        payments["paid_amount"] = pd.to_numeric(
            payments["paid_amount"], errors="coerce"
        ).fillna(0)

        payment_chart, payment_table = st.columns([1.35, 1], gap="large")
        with payment_chart:
            chart = (
                alt.Chart(payments)
                .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
                .encode(
                    y=alt.Y("payment_method:N", title=None, sort="-x"),
                    x=alt.X("paid_amount:Q", title="Paid amount (₹)", axis=alt.Axis(format="~s")),
                    color=alt.value("#2563eb"),
                    tooltip=[
                        alt.Tooltip("payment_method:N", title="Method"),
                        alt.Tooltip("paid_amount:Q", title="Paid amount", format=",.2f"),
                        alt.Tooltip("transactions:Q", title="Transactions"),
                    ],
                )
                .properties(height=260)
                .configure_view(stroke=None)
            )
            st.altair_chart(chart, use_container_width=True)

        with payment_table:
            display_payments = payments.copy()
            display_payments["paid_amount"] = display_payments["paid_amount"].apply(money)
            st.dataframe(
                display_payments,
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.info("No payment data available.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.caption(
        "Revenue is calculated as quantity × sale-time unit price "
        "for Delivered orders only. Payment totals include Paid transactions separately."
    )

except (mysql.connector.Error, sqlite3.Error) as error:
    st.error("Could not connect to the database or run the dashboard queries.")
    st.code(str(error))

