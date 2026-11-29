import csv
import re
from decimal import Decimal

import streamlit as st
from account_management import require_login
from order_summary import display_order_summary
from transactions import format_receipt, save_transaction, save_receipt_to_file

require_login()
st.title("Payment")

# --------------------------------
# Retrieve order information
# --------------------------------

if "saved_receipt" not in st.session_state or "receipt_number" not in st.session_state:
    st.warning("Please create an order first.")
    if st.button("Go back to Main Page", use_container_width=True):
        st.switch_page("app.py")
    st.stop()

if "payment_method" not in st.session_state:
    st.session_state["payment_method"] = None

receipt = st.session_state["saved_receipt"]
order = st.session_state["saved_order"]
TOTAL = Decimal(f"{receipt['final_total']:.2f}")
receipt_number = st.session_state["receipt_number"]
payment_methods = ["VISA Card", "PayNow", "PayLah", "Mastercard"]
payment_completed = st.session_state.get("payment_completed", False)

# --------------------------------
# Interface
# --------------------------------

left_col, right_col = st.columns([3, 2])

### --------------------------------
### LEFT COLUMN: Payment Input
### --------------------------------

with left_col:
    st.metric("Amount Payable", f"${TOTAL:,.2f}")

    st.divider()

    ### --------------------------------
    ### CASH SECTION
    ### --------------------------------
    cash_col, button_col = st.columns([3, 1], vertical_alignment="bottom")

    with cash_col:
        cash_received = st.text_input(
            "Cash received ($)",
            placeholder="Please key in cash amount",
            key=f"cash_{receipt_number}",
            disabled=payment_completed,
        ).strip()

    with button_col:
        charge_button = st.button(
            "Charge", use_container_width=True, disabled=payment_completed
        )

    if not payment_completed:
        if (
            st.session_state["payment_method"] == "Cash"
            and st.session_state.get("confirmed_cash") != cash_received
        ):
            st.session_state["payment_method"] = None

        if charge_button:
            st.session_state["payment_method"] = None
            if re.fullmatch(
                r"(?:[0-9]{1,16}(?:\.[0-9]{0,2})?|\.[0-9]{1,2})", cash_received
            ):
                cash_val = Decimal(cash_received)
                if cash_val >= TOTAL:
                    st.session_state["confirmed_cash"] = cash_received
                    st.session_state["payment_method"] = "Cash"
                else:
                    st.error(f"Short by: **${TOTAL - cash_val:,.2f}**")
            else:
                st.error("Enter a cash amount with up to two decimal places.")

    if st.session_state["payment_method"] == "Cash":
        change = Decimal(st.session_state["confirmed_cash"]) - TOTAL
        st.success(f"Change to return: **${change:,.2f}**")

    ### --------------------------------
    ### CASHLESS SECTION
    ### --------------------------------
    st.subheader("Select Cashless Payment Method")
    st.caption("Payment is simulated.")

    for method in payment_methods:
        if st.button(method, use_container_width=True, disabled=payment_completed):
            st.session_state["payment_method"] = method
            st.rerun()

    st.divider()

    if st.session_state["payment_method"] is not None:
        st.write(f'Selected Payment Method: **{st.session_state["payment_method"]}**')
    else:
        st.info("Please select a payment method")

    st.divider()


### --------------------------------
### RIGHT COLUMN: Order Summary
### --------------------------------
# with right_col:
#     if st.session_state["payment_completed"] == True:
#         st.markdown("## :green[:material/check_circle:]")
#         st.header("Payment Successful!")
#         st.write("Your ticket purchase has been completed.")
#         st.divider()

#     display_order_summary(receipt)
#     if st.button("Complete Order", use_container_width = True, disabled = st.session_state["payment_method"] is None):
#             st.session_state["payment_completed"] = True
#             reset_order()
#             st.switch_page("app.py")
#             # st.rerun()
#     else:
#         if st.button("Start New Order", use_container_width=True):
#             reset_order()
#             st.session_state["payment_completed"] = False
#             st.session_state["cash_placeholder"] = "Please key in cash amount"
#             st.session_state["cash_key"] += 1
#             st.switch_page("app.py")

with right_col:
    if payment_completed:
        st.markdown("## :green[:material/check_circle:]")
        st.header("Payment Successful!")
        st.write("Your ticket purchase has been completed.")
        st.divider()

    display_order_summary(receipt)

    if not payment_completed:
        if st.button(
            "Complete Order",
            use_container_width=True,
            disabled=st.session_state["payment_method"] is None,
        ):
            employee_id = st.session_state.get("employee_id")
            if not employee_id:
                st.error(
                    "Your cashier ID is missing. Sign in again to complete the order."
                )
            else:
                method = st.session_state["payment_method"]
                cash = (
                    Decimal(st.session_state["confirmed_cash"])
                    if method == "Cash"
                    else None
                )
                try:
                    st.session_state["saved_transaction"] = save_transaction(
                        receipt_number,
                        employee_id,
                        order,
                        receipt,
                        method,
                        cash,
                        cash - TOTAL if cash is not None else None,
                    )
                except (OSError, csv.Error, ValueError):
                    st.error(
                        "Could not save to transactions.csv. Check that the file is available and try again."
                    )
                else:
                    st.session_state["payment_completed"] = True
                    st.rerun()

        if st.button("Back to Edit Order"):
            st.switch_page("app.py")
    else:
        transaction = st.session_state["saved_transaction"]
        st.write(f"Receipt number: {receipt_number}")
        receipt_text = format_receipt(transaction, order, receipt)
        st.download_button(
            "Download receipt",
            data=format_receipt(transaction, order, receipt),
            file_name=f"receipt-{receipt_number}.txt",
            mime="text/plain",
            on_click=save_receipt_to_file,
            args=(receipt_number, receipt_text),
        )
        if st.button("Start New Order", use_container_width=True):
            st.switch_page("app.py")
