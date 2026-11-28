from datetime import date
from uuid import uuid4
import streamlit as st

from account_management import require_login
from order_summary import display_order_summary
from ticketing import calculate_order

st.set_page_config(page_title="Tales of Lanfang Tickets", page_icon="🎟", layout="wide")
require_login()


def reset_order():
    st.session_state.update(
        visit_date=date.today(),
        adults=0,
        children=0,
        seniors=0,
        express="No",
        wheelchairs=0,
    )


checkout = st.session_state.pop("checkout", None)
if checkout is not None:
    if "transaction" in checkout:
        reset_order()
    else:
        order_to_edit = checkout["order"]
        st.session_state.update(order_to_edit, express="Yes" if order_to_edit["express"] else "No")

st.title("Tales of Lanfang Tickets")
left_col, right_col = st.columns([3, 2])

with left_col:
    st.subheader("Visitor Details")
    visit_date = st.date_input("Visit Date", key="visit_date")
    adults = st.number_input("Adults", min_value=0, step=1, key="adults")
    children = st.number_input("Children", min_value=0, step=1, key="children")
    seniors = st.number_input("Seniors", min_value=0, step=1, key="seniors")
    express = st.radio("Express Pass", ["No", "Yes"], horizontal=True, key="express")
    wheelchairs = st.number_input("Number of wheelchairs", min_value=0, max_value=2, step=1, key="wheelchairs")

order = {
    "visit_date": visit_date,
    "adults": adults,
    "children": children,
    "seniors": seniors,
    "express": express == "Yes",
    "wheelchairs": wheelchairs,
}

with right_col:
    receipt, errors = calculate_order(order)
    display_order_summary(receipt)
    for error in errors:
        st.warning(error)

    if st.button("Go to Payment", type="primary", width="stretch", disabled=bool(errors)):
        st.session_state["checkout"] = {
            "receipt_number": uuid4().hex.upper(),
            "order": order,
            "receipt": receipt,
        }
        st.switch_page("pages/payment.py")

    st.button("Redo order", on_click=reset_order, width="stretch")
