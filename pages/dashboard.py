import streamlit as st
from account_management import is_manager, require_login

# --------------------------------
# Page Configuration
# --------------------------------

st.set_page_config(page_title="Manager Dashboard", page_icon="📊", layout="wide")


# Manager Access Control
# is_manager()

# --------------------------------
# INTERFACE
# --------------------------------

if st.button("Back to Main Page"):
    st.switch_page("app.py")

st.title("Sales and Operations Dashboard")
st.caption("Tales of Lanfang | Management Portal")

st.divider()

# dashboard tabs for different sections
overview_tab, visitor_tab, payment_tab, records_tab = st.tabs(
    ["Sales Overview", "Visitor Analysis", "Payment Analysis", "Transaction History"]
)

# --------------------------------
# TABS
# --------------------------------

# Sales Overview Tab
with overview_tab:
    st.subheader("Sales Performance")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Revenue", "$0.00", border=True)
    with col2:
        st.metric("Total Transactions", 0, border=True)
    with col3:
        st.metric("Tickets Sold", 0, border=True)
    with col4:
        st.metric("Average Transaction", "$0.00", border=True)
    st.divider()
    st.subheader("Revenue Trend")
    st.info("Revenue trend chart will be displayed here.")


# Visitor Analysis Tab
with visitor_tab:
    st.subheader("Ticket Sales by Category")
    st.info("Ticket sales chart will be displayed here.")
    st.subheader("Visitor Demand")
    st.info("Visitor demand chart will be displayed here.")


# Payment Analysis Tab
with payment_tab:
    st.subheader("Revenue by Payment Method")
    st.info("Payment analysis will be displayed here.")
    st.subheader("Cash Reconciliation")
    st.info("Cash payment summary will be displayed here.")


# Transaction History Tab
with records_tab:
    st.subheader("Employee Sales Performance")
    st.info("Employee sales chart will be displayed here.")
    st.subheader("Transaction Records")
    st.info("Transaction records will be displayed here.")
