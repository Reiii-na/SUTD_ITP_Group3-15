import csv
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

TRANSACTIONS_FILE = Path(__file__).parent / "data" / "transactions.csv"
TRANSACTION_FIELDS = (
    "receipt_number", "sold_at", "employee_id", "visit_date", "ticket_type",
    "adults", "children", "seniors", "express", "wheelchairs", "line_items",
    "tickets_subtotal", "express_cost", "discount_name", "discount_amount",
    "total", "payment_method", "cash_received", "change_due",
)
_transaction_lock = Lock()


def save_transaction(receipt_number, employee_id, order, receipt, method, cash_received, change_due):
    transaction = {
        "receipt_number": receipt_number,
        "sold_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "employee_id": employee_id,
        "visit_date": order["visit_date"].isoformat(),
        "ticket_type": receipt["ticket_type"],
        "adults": str(order["adults"]),
        "children": str(order["children"]),
        "seniors": str(order["seniors"]),
        "express": "Yes" if order["express"] else "No",
        "wheelchairs": str(order["wheelchairs"]),
        "line_items": json.dumps(receipt["lines"]),
        "tickets_subtotal": f"{receipt['tickets_subtotal']:.2f}",
        "express_cost": f"{receipt['express_cost']:.2f}",
        "discount_name": receipt["discount_name"],
        "discount_amount": f"{receipt['discount_amount']:.2f}",
        "total": f"{receipt['final_total']:.2f}",
        "payment_method": method,
        "cash_received": "" if cash_received is None else f"{cash_received:.2f}",
        "change_due": "" if change_due is None else f"{change_due:.2f}",
    }
    with _transaction_lock:
        try:
            with TRANSACTIONS_FILE.open(encoding="utf-8-sig", newline="") as file:
                reader = csv.DictReader(file, strict=True)
                if reader.fieldnames not in (None, list(TRANSACTION_FIELDS)):
                    raise ValueError("Unexpected transaction CSV columns.")
                existing_transactions = list(reader)
        except FileNotFoundError:
            existing_transactions = []

        for existing in existing_transactions:
            if None in existing or None in existing.values():
                raise ValueError("Incomplete transaction CSV row.")
            if existing["receipt_number"] == receipt_number:
                return existing

        temp_path = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", newline="", dir=TRANSACTIONS_FILE.parent,
                prefix=".transactions-", suffix=".tmp", delete=False,
            ) as file:
                temp_path = Path(file.name)
                writer = csv.DictWriter(file, fieldnames=TRANSACTION_FIELDS)
                writer.writeheader()
                writer.writerows(existing_transactions)
                writer.writerow(transaction)
                file.flush()
                os.fsync(file.fileno())
            temp_path.replace(TRANSACTIONS_FILE)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
        return transaction


def format_receipt(transaction):
    lines = [
        "Tales of Lanfang Tickets",
        f"Receipt: {transaction['receipt_number']}",
        f"Sold at: {transaction['sold_at']}",
        f"Cashier: {transaction['employee_id']}",
        f"Visit date: {transaction['visit_date']}",
        f"Ticket pricing: {transaction['ticket_type'].title()}",
        "",
    ]
    for item, quantity, unit_price, line_total in json.loads(transaction["line_items"]):
        lines.append(f"{item}: {quantity} x SGD {unit_price:.2f} = SGD {line_total:.2f}")

    lines.extend([
        "",
        f"Discount ({transaction['discount_name']}): SGD {transaction['discount_amount']}",
        f"Total: SGD {transaction['total']}",
        f"Simulated payment method: {transaction['payment_method']}",
    ])
    if transaction["payment_method"] == "Cash":
        lines.append(f"Cash received: SGD {transaction['cash_received']}")
        lines.append(f"Change: SGD {transaction['change_due']}")
    return "\n".join(lines) + "\n"
