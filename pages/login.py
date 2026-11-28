import streamlit as st
from account_management import validate_credentials

st.title("Log In")

st.divider()
username = st.text_input("Username", placeholder="Enter your username")
password = st.text_input("Password", type="password")


if st.button("Log In"):
    # Check if the username and password are valid
    is_valid, account = validate_credentials(username.strip(), password)
    # If valid, store the account details in session state and switch to the main app page
    if is_valid and account is not None:
        st.session_state['logged_in'] = True
        st.session_state["employee_id"] = account["employee_id"]
        st.session_state["username"] = account["username"]
        st.session_state["name"] = account["name"]
        st.session_state["role"] = account["role"]
        st.switch_page("app.py") 

        # if account["role"] == "Manager":
        #     st.switch_page("manager_dashboard")
    else:
        st.error("Invalid username or password")

