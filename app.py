#All imported mods
import streamlit as st 
# import mylibrary
from datetime import date
import mylibrary
from order_summary import display_order_summary

#Page config
st.set_page_config(page_title = "Tales of Lanfang Tickets", page_icon = "🎟", layout = "wide")

#Backend
receipt = None
errors = []

#Verify Cashier ID and PIN using backend
# login_valid = False


#initialise session state
if "page" not in st.session_state:
    st.session_state.page = "main"

if "cashier_id" not in st.session_state:
    st.session_state.cashier_id = None

#Reset function 
def reset_order():
    st.session_state["visit_date"] = date.today()
    st.session_state["adults"] = 0
    st.session_state["children"] = 0
    st.session_state["seniors"] = 0
    st.session_state["express"] = "No"
    st.session_state["wheelchairs"] = 0
    st.session_state["page"] = "main"
    st.session_state["payment_method"] = None
# ---------
# PAGE1: LOGIN
# ---------

# if st.session_state.page == "login":
#     st.title("Tales of Lanfang")
#     st.subheader("Cashier Login")
#     cashier_id = st.text_input("Cashier ID")
#     pin = st.text_input("PIN", type = "password")
    
#     if st.button("Login"):

#         #TODO: Replace with backend login validation
#         login_valid = True

#         if login_valid:
#              st.session_state.cashier_id = cashier_id
#              st.session_state.page = "main"
#              st.rerun()

#         else:
#             st.error("Invalid cashier ID or PIN")

# ----------------------
# PAGE2: MAIN ORDER PAGE
# ----------------------
if st.session_state.page == "main":
    st.title("Tales of Lanfang Tickets")
    #Main ordering interface goes here
    left_col, right_col = st.columns([3,2])
    with left_col:
        st.subheader("Visitor Details")
        visit_date = st.date_input("Visit Date", key = "visit_date")
        adults = st.number_input("Adults", min_value = 0, step = 1, key = "adults")
        children = st.number_input("Children", min_value = 0, step = 1, key = "children")
        seniors = st.number_input("Seniors", min_value = 0, step = 1, key = "seniors")

        express = st.radio("Express Pass",["No", "Yes"], horizontal = True, key = "express")
        wheelchairs = st.number_input("Number of wheelchairs", min_value = 0, max_value = 2, step = 1, key = "wheelchairs")
    order = {
            "visit_date":visit_date, 
             "adults":adults, 
             "children": children, 
             "seniors": seniors, 
             "express": express == "Yes", 
             "wheelchairs":wheelchairs
             }
    
    with right_col:

        # st.subheader("Order Summary")

        #Temp Receipt sample
        # receipt = {"ticket_type": "off-peak", "lines":[("Adults",2,10,20),
        #         ("Children",2,5,10),("Express Pass", 2,8,16),("Wheelchair",1,0,0)],
        #            "tickets_subtotal": 30, "express_cost": 16, "base_total": 46, "discount_name": "Family", "discount_amount": 5, "final_total": 41}
        receipt, errors = mylibrary.calculate_order(order)
        # display_order_summary(receipt)
        if errors:
            st.subheader("Order Summary")

            for error in errors:
                display_order_summary(receipt)
                st.warning(error)

        else:
            display_order_summary(receipt)
        # #Display tick type
        # st.caption(f'{receipt["ticket_type"]} Tickets')
        # st.divider()

        # # Display itemsied receipt
        # for item, quantity, unit_price, line_cost in receipt["lines"]:
        #     st.write(f"{item} x {quantity}")
        #     st.caption(f"${unit_price:.2f} each")
        #     st.write(f"**${line_cost:.2f}**")

        # st.divider()

        # #Display Totals
        # st.write(f'Tickets Subtotal: ${receipt["tickets_subtotal"]:.2f}')
        # st.write(f'Express Pass: ${receipt["express_cost"]:.2f}')
        # st.write(f'Base Total: ${receipt["base_total"]:.2f}')
        # st.write(f'Discount ({receipt["discount_name"]}): '
        #          f'- ${receipt["discount_amount"]:.2f}')

        # st.divider()
        # st.subheader(f'Final Total: ${receipt["final_total"]:.2f}')

        # st.divider()
        if st.button("Go to Payment", use_container_width = True):
            st.session_state["saved_order"] = order
            st.session_state["saved_receipt"] = receipt
            st.session_state["payment_method"] = None
            st.session_state["payment_completed"] = False
            st.switch_page("pages/payment.py")
            # st.rerun()
        st.button("Redo order", on_click = reset_order, use_container_width = True)
        
# -------------------
# PAGE3: PAYMENT PAGE
# -------------------
# elif st.session_state.page == "payment":
#     if "payment_method" not in st.session_state:
#         st.session_state["payment_method"] = None
#     if st.button("Go to Payment", use_container_width=True):
#         st.session_state["saved_order"] = order
#         st.session_state["saved_receipt"] = receipt
#         st.switch_page("pages/payment.py")
    
