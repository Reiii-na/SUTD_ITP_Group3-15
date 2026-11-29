from datetime import date
from uuid import uuid4
import streamlit as st

from account_management import is_manager, require_login
from order_summary import display_order_summary
from ticketing import calculate_order

st.set_page_config(page_title="Tales of Lanfang Tickets", page_icon="🎟", layout="wide")
require_login()

# --------------------------------
# INITIALIZATION
# --------------------------------

# if st.session_state.get("role") == "Manager":
#     if st.button("Manager Dashboard", use_container_width=True):
#         st.switch_page("pages/dashboard.py")
# --------------------------------
# Manager Navigation
# --------------------------------

if st.session_state.get("role") == "Manager":

    if st.button("Manager Dashboard", use_container_width=True):
        st.switch_page("pages/dashboard.py")

    if st.button("Manage Accounts", use_container_width=True):
        st.switch_page("pages/manage_accounts.py")


# Reset order function
def reset_order():
    st.session_state.update(
        visit_date=date.today(),
        adults=0,
        children=0,
        seniors=0,
        express="No",
        wheelchairs=0,
    )


# Check if there is a saved order in the session state
saved_order = st.session_state.pop("saved_order", None)
# If there is a saved order, clear the relevant session state variables and update the current order with the saved order details. If payment was completed, reset the order to default values.
if saved_order is not None:
    st.session_state.pop("saved_receipt", None)
    st.session_state.pop("receipt_number", None)
    st.session_state.pop("saved_transaction", None)
    st.session_state.pop("confirmed_cash", None)
    st.session_state.pop("payment_method", None)
    if st.session_state.pop("payment_completed", False):
        reset_order()
    else:
        st.session_state.update(
            saved_order, express="Yes" if saved_order["express"] else "No"
        )

# --------------------------------
# INTERFACE
# --------------------------------

st.title("Tales of Lanfang Tickets")
left_col, right_col = st.columns([3, 2])

# --------------------------------
# LEFT COLUMN: TICKET ORDER FORM
# --------------------------------

with left_col:
    st.subheader("Visitor Details")
    visit_date = st.date_input("Visit Date", key="visit_date")
    adults = st.number_input("Adults", min_value=0, step=1, key="adults")
    children = st.number_input("Children", min_value=0, step=1, key="children")
    seniors = st.number_input("Seniors", min_value=0, step=1, key="seniors")
    express = st.radio("Express Pass", ["No", "Yes"], horizontal=True, key="express")
    wheelchairs = st.number_input(
        "Number of wheelchairs", min_value=0, max_value=2, step=1, key="wheelchairs"
    )

order = {
    "visit_date": visit_date,
    "adults": adults,
    "children": children,
    "seniors": seniors,
    "express": express == "Yes",
    "wheelchairs": wheelchairs,
}

# --------------------------------
# RIGHT COLUMN: ORDER SUMMARY
# --------------------------------

with right_col:
    receipt, errors = calculate_order(order)
    display_order_summary(receipt)
    for error in errors:
        st.warning(error)

    if st.button(
        "Go to Payment", type="primary", width="stretch", disabled=bool(errors)
    ):
        st.session_state["saved_order"] = order
        st.session_state["saved_receipt"] = receipt
        st.session_state["receipt_number"] = uuid4().hex.upper()
        st.switch_page("pages/payment.py")

    st.button("Redo order", on_click=reset_order, width="stretch")
