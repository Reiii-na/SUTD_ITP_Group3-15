import csv
from datetime import datetime
from pathlib import Path
import streamlit as st

# Define the path to the accounts CSV file
accounts_file = Path(__file__).parent / "data/accounts.csv"
# Define the field names for the CSV file
fieldnames = ["employee_id", "username", "name", "password", "role", "created_date"]


# Function to load accounts from the CSV file
def load_accounts():
    accounts = []
    with open(accounts_file, mode="r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            accounts.append(row)
    return accounts


# Function to validate user credentials
def validate_credentials(username, password):
    accounts = load_accounts()
    for account in accounts:
        if account["username"] == username and account["password"] == password:
            return True, account
    return False, None


# Function to check if a username already exists
def username_exists(username):
    accounts = load_accounts()
    for account in accounts:
        if account["username"] == username:
            return True
    return False


# Function to generate a new employee ID based on the role
def generate_employee_id(role):
    accounts = load_accounts()
    highest_id = 0

    if role == "Manager":
        prefix = "M"
    elif role == "Staff":
        prefix = "S"

    for account in accounts:
        if account["role"] == role:
            number = int(
                account["employee_id"][1:]
            )  # Assuming employee_id starts with a letter followed by numbers
            if number > highest_id:
                highest_id = number
    return f"{prefix}{highest_id + 1:03d}"  # Format as M001, S001, etc.


# Function to create a new staff account by manager
def create_staff_account(username, name, password):
    # Check if the username already exists
    if username_exists(username):
        raise ValueError("Username already exists")
    # Generate a new employee ID for the staff member
    employee_id = generate_employee_id("Staff")
    # Create a new account dictionary
    new_account = {
        "employee_id": employee_id,
        "username": username,
        "name": name,
        "password": password,
        "role": "Staff",
        "created_date": datetime.now().strftime("%Y-%m-%d"),
    }
    # Append the new account to the CSV file
    with open(accounts_file, mode="a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writerow(new_account)


# Function to control access based on login status and user role
def require_login():
    # Check if the user is logged in
    if not st.session_state.get("logged_in", False):
        st.error("You must be logged in to access this page.")
        st.switch_page("pages/login.py")
    # Display logout button for logged-in users
    logout()


# Function to check if the user is a manager
def is_manager():
    require_login()  # Ensure the user is logged in first
    # Check if the user is a manager
    if st.session_state.get("role") != "Manager":
        st.error("You do not have permission to access this page.")
        if st.button("Go to Main Page"):
            st.switch_page("app.py")
        st.stop()


# Function to log out the user and clear session state
# def logout():
#     if st.sidebar.button("Log Out", use_container_width=True):
#         # Clear all session state information
#         st.session_state.clear()
#         # Redirect user to login page
#         st.switch_page("pages/login.py")


def logout():

    with st.sidebar:
        st.divider()
        # Display current user information
        st.write(f"Welcome, {st.session_state['name']}")
        st.caption(f"Employee ID: {st.session_state['employee_id']}")
        st.caption(f"Role: {st.session_state['role']}")
        # Log out current user
        if st.button("Log Out", use_container_width=True):
            st.session_state.clear()
            st.switch_page("pages/login.py")
