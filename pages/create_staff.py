import streamlit as st

from account_management import (
    is_manager,
    load_accounts,
    username_exists,
    create_staff_account,
)

# --------------------------------
# Page Configuration
# --------------------------------

st.set_page_config(page_title="Manage Accounts", page_icon="👥", layout="wide")

# Only allow managers to access this page
is_manager()

# --------------------------------
# Page Header
# --------------------------------

if st.button("Back to Main Page"):
    st.switch_page("app.py")

st.title("Manage Staff Accounts")
st.caption("Tales of Lanfang | Account Management")

st.divider()

# --------------------------------
# Interface
# --------------------------------

left_col, right_col = st.columns([2, 3])

# --------------------------------
# LEFT COLUMN: Create Staff Account
# --------------------------------

with left_col:

    st.subheader("Create Staff Account")

    with st.form("create_staff_form", clear_on_submit=False):

        name = st.text_input("Full Name")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")

        submitted = st.form_submit_button("Create Account", use_container_width=True)

    if submitted:

        # Remove unnecessary spaces
        name = name.strip()
        username = username.strip()

        # Validate user input
        if not name or not username or not password:
            st.error("Please fill in all required fields.")

        elif username_exists(username):
            st.error("Username already exists.")

        elif len(password) < 2:
            st.error("Password must contain at least 2 characters.")

        elif password != confirm_password:
            st.error("Passwords do not match.")

        else:
            try:
                create_staff_account(username, name, password)
                st.toast("Staff account created successfully!", icon="✅")
                st.rerun()

            except Exception as e:
                st.toast(f"Unable to create account: {e}", icon="❌")

# --------------------------------
# RIGHT COLUMN: Display Existing Accounts
# --------------------------------

with right_col:

    st.subheader("Existing Employee Accounts")

    accounts = load_accounts()

    # Store account information without passwords
    display_accounts = []

    for account in accounts:

        display_accounts.append(
            {
                "Employee ID": account["employee_id"],
                "Name": account["name"],
                "Username": account["username"],
                "Role": account["role"],
                "Created Date": account["created_date"],
            }
        )

    st.caption(f"Total accounts: {len(accounts)}")

    st.dataframe(display_accounts, hide_index=True, use_container_width=True)
