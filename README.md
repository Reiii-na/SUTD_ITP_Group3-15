# Tales of Lanfang Ticketing Counter Management System

Tales of Lanfang is a staff-operated ticket counter app built with Python and Streamlit. A cashier signs in, enters visitor details, reviews the calculated price, records a simulated payment, and downloads an itemised receipt. Each completed sale is stored in a local CSV file.

- [Run the app](#run-the-app)
- [System architecture](#system-architecture)
- [Cashier workflow](#cashier-workflow)
- [Ticket prices and business rules](#ticket-prices-and-business-rules)
- [How checkout saves a sale](#how-checkout-saves-a-sale)
- [Data files and receipts](#data-files-and-receipts)
- [Troubleshooting](#troubleshooting)

## Run the app

The project has been verified with Python 3.14.7 and Streamlit 1.67.0. From the folder containing `app.py`, run both commands with the same Python interpreter.

```console
python -m pip install streamlit==1.67.0
python -m streamlit run app.py
```

On Windows, you can substitute `py -3` for `python`. Open `http://localhost:8501` and sign in with an existing demo account configured in [data/accounts.csv](data/accounts.csv). The sidebar page menu is hidden, so use the buttons on each page to move through the app.

## System architecture

Streamlit pages handle inputs and navigation. Python modules handle credential checks, pricing, the shared order summary, and transaction storage.

```mermaid
flowchart LR
    cashier["Cashier in browser"] --> order["Order page: app.py"]
    order -->|"Sign-in required"| login["Login page: pages/login.py"]
    login -->|"Successful sign-in"| order
    login --> accounts["Account checks: account_management.py"]
    accounts --> accountCsv[("data/accounts.csv")]
    order --> pricing["Validation and pricing: ticketing.py"]
    order --> summary["Shared summary: order_summary.py"]
    order -->|"Order and receipt in session state"| payment["Payment page: pages/payment.py"]
    payment --> summary
    payment --> storage["Save sale and format receipt: transactions.py"]
    storage --> salesCsv[("data/transactions.csv")]
    payment -->|"Download receipt"| download["Receipt text file"]
```

| File or folder | Responsibility |
| --- | --- |
| [app.py](app.py) | Starts the app, checks sign-in, accepts visitor details, and sends valid orders to checkout. Restores an edited order or clears the form after a completed sale. |
| [pages/login.py](pages/login.py) | Validates the sign-in form and stores the cashier's employee ID, username, name, and role in the session. |
| [account_management.py](account_management.py) | Loads accounts from CSV, compares credentials, and provides sign-in and role-check helpers. It also contains staff account creation helpers. |
| [ticketing.py](ticketing.py) | Validates orders, chooses the pricing period, computes ticket and Express Pass costs, and applies the best discount. |
| [order_summary.py](order_summary.py) | Displays itemised ticket lines, subtotals, discount, and final total on both order and payment pages. |
| [pages/payment.py](pages/payment.py) | Validates cash, records the selected payment method, completes the sale, and offers a receipt download. |
| [transactions.py](transactions.py) | Writes completed sales to CSV and formats saved transaction data as receipt text. |
| [.streamlit/config.toml](.streamlit/config.toml) | Hides Streamlit's automatic sidebar page navigation. |
| [data/](data/) | Holds the accounts and completed transactions CSV files. |
| `receipt/` and `old version/` | Contain saved receipt examples and earlier code snapshots. The live workflow uses the files listed above. |

## Cashier workflow

```mermaid
flowchart TD
    login["Log in"] --> account{"Valid account?"}
    account -->|No| login
    account -->|Yes| order["Enter visit date, quantities, and options"]
    order --> check{"Order passes validation?"}
    check -->|No| order
    check -->|Yes| payment["Select Go to Payment"]
    payment -->|Back to Edit Order| order
    payment --> method{"Payment method"}
    method -->|Cash| cash["Enter cash received and select Charge"]
    cash --> enough{"Valid amount covers the total?"}
    enough -->|No| cash
    enough -->|Yes| change["Show change due"]
    method -->|Cashless| simulated["Select a simulated method"]
    change --> complete["Select Complete Order"]
    simulated --> complete
    complete --> saved{"CSV write succeeded?"}
    saved -->|No| retry["Show save error"]
    retry --> complete
    saved -->|Yes| success["Show confirmation and receipt number"]
    success -->|Optional| receipt["Download receipt"]
    success --> new["Start New Order"]
    receipt --> new
    new --> order
```

1. **Log In** with your staff username and password. A valid account opens the order page.
2. Choose the **Visit Date** and enter the number of adults, children, and seniors. Add **Express Pass** or wheelchairs if needed.
3. Check the **Order Summary** and fix any validation messages. Select **Go to Payment** to continue or **Redo order** to clear the form.
4. For **cash**, enter the amount received and select **Charge**. The app shows either the change due or the shortfall. If you edit a confirmed cash amount, select **Charge** again. For **simulated cashless payment**, choose **VISA Card**, **Mastercard**, **PayNow**, or **PayLah**.
5. Use **Back to Edit Order** to revise the visitor details. The order page restores your inputs so you can adjust them and review the new total.
6. Select **Complete Order**. After the transaction is saved, the app shows **Payment Successful!** and the receipt number.
7. Use **Download receipt** to save the text receipt through your browser. **Start New Order** clears the form and checkout details for the next sale.

## Ticket prices and business rules

All prices are in Singapore dollars (SGD). Pricing is based on the **visit date**.

| Item | Off-peak (Mon–Thu) | Peak (Fri–Sun) |
| --- | ---: | ---: |
| Adult ticket | $10.00 | $12.00 |
| Child ticket | $5.00 | $6.00 |
| Senior ticket | $6.00 | $7.00 |
| Express Pass | $8.00 | $12.00 |
| Wheelchair | Free | Free |

An order needs at least one visitor. If it includes children, it also needs at least one adult or senior. Wheelchairs are limited to two per order and cannot outnumber the visitors. Choosing **Express Pass** adds one pass for each adult and senior.

| Discount | Eligibility | Saving |
| --- | --- | --- |
| Family | Each bundle of two adults or seniors and two children | $5.00 off-peak or $6.00 peak per bundle |
| Group | At least 10 visitors | 15% of the ticket subtotal, excluding Express Pass charges |

The app checks both discounts and applies the largest eligible saving. The final total is the ticket subtotal plus Express Pass charges, minus the selected discount.

### Worked example

An off-peak order for two adults and two children with Express Passes and one wheelchair has the following breakdown.

| Line | Calculation | Amount |
| --- | --- | ---: |
| Adult tickets | 2 × $10.00 | $20.00 |
| Child tickets | 2 × $5.00 | $10.00 |
| Express Passes | 2 × $8.00 | $16.00 |
| Wheelchair | 1 × $0.00 | $0.00 |
| Family discount | 1 eligible bundle | −$5.00 |
| **Final total** | | **$41.00** |
| **Change from $50.00** | $50.00 − $41.00 | **$9.00** |

## How checkout saves a sale

```mermaid
sequenceDiagram
    participant C as Cashier
    participant O as Order page
    participant S as Streamlit session
    participant P as Payment page
    participant T as transactions.py
    participant F as Transactions CSV
    C->>O: Go to Payment
    O->>S: Store saved_order, saved_receipt, and receipt_number
    O->>P: Switch to payment page
    P->>S: Read order, receipt, and signed-in cashier
    C->>P: Choose payment and select Complete Order
    P->>T: save_transaction(...)
    T->>F: Check for the receipt number
    alt Receipt number already exists
        F-->>T: Return the existing sale
    else New receipt number
        T->>F: Save the new sale
    end
    alt Sale saved or already recorded
        T-->>P: Return the saved sale
        P->>S: Store saved_transaction and mark payment_completed
        P-->>C: Show confirmation and offer receipt download
    else File cannot be saved
        T-->>P: Raise an error
        P-->>C: Show the error and allow a retry
    end
```

| Session keys | Purpose |
| --- | --- |
| `logged_in`, `employee_id`, `username`, `name`, `role` | Identify the signed-in cashier. The sale records the employee ID. |
| `saved_order`, `saved_receipt`, `receipt_number` | Carry the visitor inputs, calculated totals, and checkout identifier from the order page to the payment page. |
| `payment_method`, `confirmed_cash` | Hold the selected method and, for cash, the amount confirmed using **Charge**. |
| `payment_completed`, `saved_transaction` | Enable the success message and receipt download after storage succeeds. |

Streamlit holds draft orders in server-side state for the cashier's session. Returning to edit restores the visitor fields from `saved_order` and clears the previous payment selection. Clicking **Go to Payment** creates a new receipt number for the revised checkout. Retrying **Complete Order** within the same checkout reuses its receipt number.

`save_transaction()` checks for the receipt number before writing. For a new sale it writes the updated CSV to a temporary file, then replaces the original in one operation. This protects the existing CSV if the write fails partway. Within one app process, a lock serialises writes from different cashier sessions.

## Data files and receipts

### Accounts CSV

[data/accounts.csv](data/accounts.csv) holds one record per account. The fields are `employee_id`, `username`, `name`, `password`, `role`, and `created_date`. The current demo compares passwords as plain text, so use demo credentials and keep the accounts file private.

### Transactions CSV

[data/transactions.csv](data/transactions.csv) holds one row per completed sale and persists after Streamlit closes.

| Fields | Contents |
| --- | --- |
| `receipt_number`, `sold_at`, `employee_id` | Unique receipt number, sale timestamp in Singapore time, and cashier ID. |
| `visit_date`, `ticket_type`, `adults`, `children`, `seniors`, `express`, `wheelchairs` | Visit date, pricing period, and selected quantities and options. |
| `line_items` | A JSON list storing each item's name, quantity, unit price, and line total at checkout. |
| `tickets_subtotal`, `express_cost`, `discount_name`, `discount_amount`, `total` | The pricing breakdown and final amount in SGD. |
| `payment_method`, `cash_received`, `change_due` | The simulated payment method and cash amounts. The two cash fields are blank for cashless sales. |

For example, the `line_items` value for two $10.00 adult tickets is `[["Adults", 2, 10, 20]]`. JSON lets the list fit in one CSV cell while preserving the original prices. `format_receipt()` reads that list back to render each receipt line.

### Downloaded receipt

After a sale, **Download receipt** produces `receipt-<receipt_number>.txt`. It includes the cashier ID, sale timestamp, visit date, ticket lines, discount, total, and payment method. Cash receipts also show the cash received and change. The browser uses its configured download location.

## Current scope

The app is a local ticket counter demonstration. Payments are simulated, and wheelchair checks apply to an individual order. Separate account administration, transaction lookup, and daily sales reporting are later phases. The CSV implementation is designed for one running Streamlit server.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| **Go to Payment** is disabled | Resolve the order warnings. For example, an order with children needs an accompanying adult or senior. |
| Payment shows **Please create an order first.** | Go back to the order page and use **Go to Payment** from the current session. The payment page needs the order and receipt from that session. |
| **Complete Order** is disabled | Choose a cashless method or enter sufficient cash and select **Charge**. |
| The app cannot save `transactions.csv` | Close the CSV if a spreadsheet editor has it open. Check that the app can write to the `data/` folder, then retry **Complete Order**. |
| An import error persists after a code change | Stop Streamlit with `Ctrl+C`, then run `python -m streamlit run app.py` from the project folder again. |
