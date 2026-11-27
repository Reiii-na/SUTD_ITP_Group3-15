import streamlit as st
from app import reset_order
from order_summary import display_order_summary


st.title("Payment")

# --------------------------------
# Retrieve order information
# --------------------------------

if "saved_receipt" not in st.session_state:
    st.warning("Please create an order first.")
    if st.button("Go back to Main Page", use_container_width=True):
        st.switch_page("app.py")
    st.stop()

if "payment_method" not in st.session_state:
    st.session_state["payment_method"] = None

receipt = st.session_state['saved_receipt']
order = st.session_state['saved_order']
TOTAL = receipt["final_total"]

payment_methods = ["Cash", "VISA Card", "PayNow", "PayLah", "Mastercard"]

# --------------------------------
# Initialize session state 
# --------------------------------
# Assign default values for cash_placeholder and cash_key if they don't exist in session state
if "cash_placeholder" not in st.session_state:
    st.session_state["cash_placeholder"] = "Please key in cash amount"
if "cash_key" not in st.session_state:
    st.session_state["cash_key"] = 0
# Assign default value for payment_completed if it doesn't exist in session state
if "payment_completed" not in st.session_state:
    st.session_state["payment_completed"] = False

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
            placeholder=st.session_state["cash_placeholder"],
            key=f"cash_{st.session_state['cash_key']}"
        )

    with button_col:
        charge_button = st.button("Charge", use_container_width=True)

    if charge_button:
        try:
            cash_val = float(cash_received)

            if cash_val >= TOTAL:
                change = cash_val - TOTAL
                st.success(f"Change to return: **${change:,.2f}**")
                st.session_state["payment_method"] = "Cash"

            elif cash_val < TOTAL:
                st.error(f"Short by: **${TOTAL - cash_val:,.2f}**")
                st.session_state["payment_method"] = None

        except ValueError:
            st.session_state["cash_placeholder"] = "Please enter a valid number"
            st.session_state["cash_key"] += 1
            st.session_state["payment_method"] = None
            st.rerun()

    ### --------------------------------
    ### CASHLESS SECTION
    ### --------------------------------    
    st.subheader("Select Cashless Payment Method")

    for method in payment_methods:
        if st.button(method, use_container_width = True):
            st.session_state["payment_method"] = method
            st.rerun()

    st.divider()

    if "payment_method" in st.session_state:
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
    if st.session_state["payment_completed"] == True:
        st.markdown("## :green[:material/check_circle:]")
        st.header("Payment Successful!")
        st.write("Your ticket purchase has been completed.")
        st.divider()

    display_order_summary(receipt)

    if st.session_state["payment_completed"] == False:
        if st.button(
            "Complete Order",
            use_container_width=True,
            disabled=st.session_state["payment_method"] is None
        ):
            st.session_state["payment_completed"] = True
            st.rerun()

    else:
        if st.button("Start New Order", use_container_width=True):
            reset_order()
            st.session_state["payment_completed"] = False
            st.session_state["cash_placeholder"] = "Please key in cash amount"
            st.session_state["cash_key"] += 1
            st.switch_page("app.py")
