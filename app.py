ORDER BY order_count DESC
"""
status_df = run_query(status_query, tuple(query_params))

# Payment method breakdown (independent payment status view)
payment_query = """
SELECT
    payment_method,
    COUNT(*) AS transactions,
    SUM(CASE WHEN payment_status = 'Paid' THEN amount ELSE 0 END) AS paid_amount
FROM payments
WHERE payment_date BETWEEN %s AND %s
GROUP BY payment_method
ORDER BY paid_amount DESC
payment_query = """
SELECT
    payment_method,
    COUNT(*) AS transactions,
    SUM(CASE WHEN payment_status = 'Paid' THEN amount ELSE 0 END) AS paid_amount
FROM payments
WHERE payment_date BETWEEN %s AND %s
GROUP BY payment_method
ORDER BY paid_amount DESC
"""
payments = run_query(payment_query, (start_date, end_date))

left, right = st.columns(2)
with left:
    st.subheader("Orders by Status")
    if not status_df.empty:
        st.bar_chart(status_df.set_index("order_status")["order_count"])
    else:
        st.info("No order-status data.")

with right:
    st.subheader("Payments by Method")
    if not payments.empty:
        payments["paid_amount"] = pd.to_numeric(payments["paid_amount"])
        st.bar_chart(payments.set_index("payment_method")["paid_amount"])
        display_payments = payments.copy()
        display_payments["paid_amount"] = display_payments["paid_amount"].map(money)
        st.dataframe(display_payments, use_container_width=True, hide_index=True)
    else:
        st.info("No payment data.")

st.caption(
    "Revenue definition: sum of quantity × sale-time unit price for Delivered orders only. "
    "Payment totals are shown separately because payment status and order status are different."
)

