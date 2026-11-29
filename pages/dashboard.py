import streamlit as st
from datetime import date

from account_management import is_manager, require_login
from transactions import load_transactions
from manage_dashboard import (
    filter_transactions,
    calculate_statistics,
    calculate_revenue_trend,
    calculate_payment_sales,
)

# --------------------------------
# Page Configuration
# --------------------------------
require_login()

st.set_page_config(page_title="Manager Dashboard", page_icon="📊", layout="wide")

# Only allow managers to access the dashboard
is_manager()
if st.button("Back to Main Page"):
    st.switch_page("app.py")

st.title("Manager Dashboard")
st.caption("Tales of Lanfang | Sales Report")

st.divider()

# --------------------------------
# Load Transaction Data
# --------------------------------

transactions = load_transactions()

if not transactions:
    st.info("No transaction records available.")

    if st.button("Back to Main Page"):
        st.switch_page("app.py")

    st.stop()

# --------------------------------
# Report Filters
# --------------------------------

# Find the earliest transaction date
earliest_date = date.today()

for transaction in transactions:
    sold_date = date.fromisoformat(transaction["sold_at"].split(" ")[0])
    if sold_date < earliest_date:
        earliest_date = sold_date

# Display date filters
col1, col2 = st.columns(2)

with col1:
    start_date = st.date_input("Start Date", value=earliest_date)

with col2:
    end_date = st.date_input("End Date", value=date.today())

# Validate selected date range
if start_date > end_date:
    st.warning("Start date cannot be later than end date.")
    st.stop()

# Retrieve transactions within selected date range
filtered_transactions = filter_transactions(transactions, start_date, end_date)

# --------------------------------
# Sales Overview
# --------------------------------

statistics = calculate_statistics(filtered_transactions)

st.subheader("Sales Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Revenue", f"${statistics['total_revenue']:,.2f}", border=True)
with col2:
    st.metric("Total Transactions", statistics["total_transactions"], border=True)
with col3:
    st.metric("Tickets Sold", statistics["total_tickets"], border=True)
with col4:
    st.metric(
        "Average Transaction", f"${statistics['average_transaction']:,.2f}", border=True
    )

st.divider()

# --------------------------------
# Revenue Trend
# --------------------------------

st.subheader("Revenue Trend")

period = st.radio("Reporting Frequency", ["Daily", "Monthly"], horizontal=True)

revenue = calculate_revenue_trend(filtered_transactions, period)

# Sort dates in chronological order
dates = sorted(revenue.keys())
amounts = []

for day in dates:
    amounts.append(revenue[day])

# Display revenue chart
if revenue:
    st.line_chart({"Period": dates, "Revenue": amounts}, x="Period", y="Revenue")
else:
    st.info("No revenue data available for this period.")

st.divider()

# --------------------------------
# Ticket and Payment Analysis
# --------------------------------

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Ticket Sales by Category")
    st.bar_chart(
        {
            "Category": ["Adults", "Children", "Seniors"],
            "Quantity": [
                statistics["adults"],
                statistics["children"],
                statistics["seniors"],
            ],
        },
        x="Category",
        y="Quantity",
    )

with right_col:
    st.subheader("Revenue by Payment Method")
    payment_sales = calculate_payment_sales(filtered_transactions)
    if payment_sales:
        st.bar_chart(
            {
                "Payment Method": list(payment_sales.keys()),
                "Revenue": list(payment_sales.values()),
            },
            x="Payment Method",
            y="Revenue",
        )
    else:
        st.info("No payment data available.")

st.divider()

# --------------------------------
# Transaction History
# --------------------------------

st.subheader("Transaction History")

st.caption(f"Total records: {len(filtered_transactions)}")

if filtered_transactions:
    st.dataframe(filtered_transactions, hide_index=True, use_container_width=True)
else:
    st.info("No transactions match the selected date range.")
