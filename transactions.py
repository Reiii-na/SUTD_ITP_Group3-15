import csv
import os
from datetime import datetime
from ticketing import prices

TRANSACTIONS_FILE = "data/transactions.csv"

TRANSACTION_FIELDS = [
    "receipt_number",
    "sold_at",
    "employee_id",
    "visit_date",
    "adults",
    "children",
    "seniors",
    "discount_amount",
    "total",
    "payment_method",
    "cash_received",
    "change_due",
]


# Save completed transaction
def save_transaction(receipt_number, employee_id, order, receipt, payment):
    transaction = {
        "receipt_number": receipt_number,
        "sold_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "employee_id": employee_id,
        "visit_date": str(order["visit_date"]),
        "adults": order["adults"],
        "children": order["children"],
        "seniors": order["seniors"],
        "discount_amount": receipt["discount_amount"],
        "total": receipt["final_total"],
        "payment_method": payment["method"],
        "cash_received": payment["cash_received"],
        "change_due": payment["change_due"],
    }

    # Check if transaction already exists
    transactions = load_transactions()
    for existing in transactions:
        if existing["receipt_number"] == receipt_number:
            return existing
    # Check if the file is empty
    try:
        with open(TRANSACTIONS_FILE, "r") as file:
            file_empty = file.read(1) == ""
    except FileNotFoundError:
        file_empty = True
    # Save transaction into CSV
    with open(TRANSACTIONS_FILE, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=TRANSACTION_FIELDS)
        if file_empty:
            writer.writeheader()
        writer.writerow(transaction)
    return transaction


# Load all transactions
def load_transactions():
    transactions = []
    try:
        with open(TRANSACTIONS_FILE, "r", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                transactions.append(row)
    except FileNotFoundError:
        pass  # If the file doesn't exist, return an empty list
    return transactions


# Function to format the receipt for download
def format_receipt(transaction, order, receipt):
    ticket_type = receipt["ticket_type"]
    adult_price = prices[ticket_type]["adult"]
    child_price = prices[ticket_type]["child"]
    senior_price = prices[ticket_type]["senior"]
    receipt_lines = [
        "Tales of Lanfang Tickets",
        "------------------------",
        f"Receipt Number: {transaction['receipt_number']}",
        f"Sold At: {transaction['sold_at']}",
        f"Cashier: {transaction['employee_id']}",
        f"Visit Date: {transaction['visit_date']}",
        "",
        "Ticket Summary:",
        f"Adults: {order['adults']} x ${adult_price:.2f}",
        f"Children: {order['children']} x ${child_price:.2f}",
        f"Seniors: {order['seniors']} x ${senior_price:.2f}",
    ]

    if order["express"]:
        quantity = order["adults"] + order["children"] + order["seniors"]
        express_price = prices[ticket_type]["express"]
        receipt_lines.append(f"Express Pass: {quantity} x ${express_price:.2f}")

    if order["wheelchairs"] > 0:
        receipt_lines.append(f"Wheelchairs: {order['wheelchairs']} (Free)")

    receipt_lines += [
        f"\nTickets Subtotal: ${receipt['tickets_subtotal']:.2f}",
        f"Express Subtotal: ${receipt['express_subtotal']:.2f}",
        f"Discount Applied: ${receipt['discount_amount']:.2f}",
        f"Total: ${float(transaction['total']):.2f}",
        "",
        f"Payment Method: {transaction['payment_method']}",
    ]

    if transaction["payment_method"] == "Cash":
        receipt_lines.append(
            f"Cash Received: ${float(transaction['cash_received']):.2f}"
        )
        receipt_lines.append(f"Change Due: ${float(transaction['change_due']):.2f}")
    receipt_lines.append("------------------------")
    receipt_lines.append("Thank you for your purchase!")
    return "\n".join(receipt_lines)


# Function to save the receipt into receipts folder as a text file
def save_receipt_to_file(receipt_number, text):
    filename = f"receipts/receipt-{receipt_number}.txt"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(text)
    return filename
