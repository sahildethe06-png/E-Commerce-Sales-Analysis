# Payment analysis query
payment_query = """
SELECT
    payment_method,
    COUNT(*) AS transactions,
    COALESCE(
        SUM(
            CASE
                WHEN payment_status = 'Paid' THEN amount
                ELSE 0
            END
        ), 0
    ) AS paid_amount
FROM payments
WHERE payment_date BETWEEN %s AND %s
GROUP BY payment_method
ORDER BY paid_amount DESC;
"""

payments = run_query(
    payment_query,
    (start_date, end_date)
)

# Ensure numeric data types
if not payments.empty:
    payments["transactions"] = pd.to_numeric(
        payments["transactions"], errors="coerce"
    ).fillna(0)

    payments["paid_amount"] = pd.to_numeric(
        payments["paid_amount"], errors="coerce"
    ).fillna(0)

# Dashboard layout
left, right = st.columns(2)

# Orders by status
with left:
    st.subheader("Orders by Status")

    if not status_df.empty:
        status_df["order_count"] = pd.to_numeric(
            status_df["order_count"], errors="coerce"
        ).fillna(0)

        st.bar_chart(
            status_df.set_index("order_status")["order_count"]
        )
    else:
        st.info("No order-status data available for the selected dates.")

# Payments by method
with right:
    st.subheader("Payments by Method")

    if not payments.empty:

        st.bar_chart(
            payments.set_index("payment_method")["paid_amount"]
        )

        display_payments = payments.copy()

        display_payments["paid_amount"] = (
            display_payments["paid_amount"].apply(money)
        )

        st.dataframe(
            display_payments,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No payment data available for the selected dates.")

# Footer
st.caption(
    "Revenue is calculated as quantity × sale-time unit price "
    "for Delivered orders only. Payment totals include successful "
    "Paid transactions and are displayed separately."
)

