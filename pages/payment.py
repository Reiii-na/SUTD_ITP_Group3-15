import csv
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

# Initialize payment method
if "payment_method" not in st.session_state:
    st.session_state["payment_method"] = None

# Retrieve saved information from main page
receipt = st.session_state["saved_receipt"]
order = st.session_state["saved_order"]
TOTAL = round(receipt["final_total"], 2)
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

        # Reset payment method if the cash amount is changed
        if st.session_state["payment_method"] == "Cash":
            if st.session_state.get("confirmed_cash") != cash_received:
                st.session_state["payment_method"] = None

        # Validate cash payment when Charge button is clicked
        if charge_button:
            st.session_state["payment_method"] = None

            try:
                cash_val = float(cash_received)

                # Check if cash amount is valid
                if not 0 <= cash_val <= 100000:
                    st.error("Please enter a valid cash amount.")

                # Check if cash received is sufficient
                elif cash_val >= TOTAL:
                    st.session_state["confirmed_cash"] = cash_received
                    st.session_state["payment_method"] = "Cash"

                else:
                    st.error(f"Short by: **${TOTAL - cash_val:,.2f}**")

            except ValueError:
                st.error("Please enter a valid number.")

    # Calculate and display change
    if st.session_state["payment_method"] == "Cash":
        cash_val = float(st.session_state["confirmed_cash"])
        change = round(cash_val - TOTAL, 2)
        st.success(f"Change to return: **${change:,.2f}**")

    ### --------------------------------
    ### CASHLESS SECTION
    ### --------------------------------

    st.subheader("Select Cashless Payment Method")
    st.caption("Payment is simulated.")

    # Display available cashless payment methods
    for method in payment_methods:
        if st.button(method, use_container_width=True, disabled=payment_completed):
            st.session_state["payment_method"] = method
            st.rerun()

    st.divider()

    # Display selected payment method
    if st.session_state["payment_method"] is not None:
        st.write(f'Selected Payment Method: **{st.session_state["payment_method"]}**')
    else:
        st.info("Please select a payment method")

    st.divider()


### --------------------------------
### RIGHT COLUMN: Order Summary
### --------------------------------

with right_col:

    # Display successful payment message
    if payment_completed:
        st.markdown("## :green[:material/check_circle:]")
        st.header("Payment Successful!")
        st.write("Your ticket purchase has been completed.")
        st.divider()

    display_order_summary(receipt)

    ### --------------------------------
    ### COMPLETE ORDER
    ### --------------------------------

    if not payment_completed:
        if st.button(
            "Complete Order",
            use_container_width=True,
            disabled=st.session_state["payment_method"] is None,
        ):

            # Retrieve employee ID from login information
            employee_id = st.session_state.get("employee_id")

            if not employee_id:
                st.error("Your cashier ID is missing. Please log in again.")

            else:
                method = st.session_state["payment_method"]

                # Store cash payment information
                if method == "Cash":
                    cash = float(st.session_state["confirmed_cash"])
                    change = round(cash - TOTAL, 2)

                    payment = {
                        "method": method,
                        "cash_received": f"{cash:.2f}",
                        "change_due": f"{change:.2f}",
                    }

                # Leave cash information empty for cashless payment
                else:
                    payment = {"method": method, "cash_received": "", "change_due": ""}

                # Save completed transaction into CSV
                try:
                    st.session_state["saved_transaction"] = save_transaction(
                        receipt_number, employee_id, order, receipt, payment
                    )

                except (OSError, csv.Error, ValueError):
                    st.error("Could not save to transactions.csv. Please try again.")

                else:
                    st.session_state["payment_completed"] = True
                    st.rerun()

        # Return to main page to edit current order
        if st.button("Back to Edit Order"):
            st.switch_page("app.py")

    ### --------------------------------
    ### DOWNLOAD RECEIPT
    ### --------------------------------

    else:
        # Retrieve completed transaction information
        transaction = st.session_state["saved_transaction"]
        st.write(f"Receipt number: {receipt_number}")

        # Generate receipt using existing information
        receipt_text = format_receipt(transaction, order, receipt)

        # Save receipt directly into receipts folder
        if st.button("Save Receipt", use_container_width=True):
            try:
                save_receipt_to_file(receipt_number, receipt_text)
                st.toast("Receipt has been saved successfully!", icon="✅")
            except Exception as e:
                st.toast(f"Failed to save receipt: {e}", icon="❌")

        # Return to main page to start a new order
        if st.button("Start New Order", use_container_width=True):
            st.switch_page("app.py")
