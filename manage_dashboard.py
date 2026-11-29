from datetime import date


# --------------------------------
# Filter transactions by date
# --------------------------------
def filter_transactions(transactions, start_date, end_date):

    filtered_transactions = []

    for transaction in transactions:

        sold_date = date.fromisoformat(transaction["sold_at"].split(" ")[0])

        if start_date <= sold_date <= end_date:
            filtered_transactions.append(transaction)

    return filtered_transactions


# --------------------------------
# Calculate sales statistics
# --------------------------------
def calculate_statistics(transactions):

    total_revenue = 0
    total_adults = 0
    total_children = 0
    total_seniors = 0

    for transaction in transactions:

        total_revenue += float(transaction["total"])
        total_adults += int(transaction["adults"])
        total_children += int(transaction["children"])
        total_seniors += int(transaction["seniors"])

    total_tickets = total_adults + total_children + total_seniors
    total_transactions = len(transactions)

    if total_transactions > 0:
        average_transaction = total_revenue / total_transactions
    else:
        average_transaction = 0

    statistics = {
        "total_revenue": total_revenue,
        "total_transactions": total_transactions,
        "total_tickets": total_tickets,
        "average_transaction": average_transaction,
        "adults": total_adults,
        "children": total_children,
        "seniors": total_seniors,
    }

    return statistics


# --------------------------------
# Calculate revenue trend
# --------------------------------
def calculate_revenue_trend(transactions, period):

    revenue = {}

    for transaction in transactions:

        sold_date = transaction["sold_at"].split(" ")[0]

        # Group transactions by day or month
        if period == "Daily":
            label = sold_date
        else:
            label = sold_date[:7]

        # Initialize revenue for a new day or month
        if label not in revenue:
            revenue[label] = 0

        revenue[label] += float(transaction["total"])

    return revenue


# --------------------------------
# Calculate revenue by payment method
# --------------------------------
def calculate_payment_sales(transactions):
    payment_sales = {}
    for transaction in transactions:
        method = transaction["payment_method"]
        if method not in payment_sales:
            payment_sales[method] = 0
        payment_sales[method] += float(transaction["total"])
    return payment_sales
