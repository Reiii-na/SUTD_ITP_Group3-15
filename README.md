# 🎟️ Tales of Lanfang Ticketing Counter Management System

A staff-operated ticket counter for visitor admissions. Cashiers price tickets, record payments, and save itemised receipts. Managers can also review sales and create staff accounts.

[![Python 3.14.7](https://img.shields.io/badge/Python-3.14.7-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/release/python-3147/)
[![Streamlit 1.67.0](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B?logo=streamlit&logoColor=white)](https://pypi.org/project/streamlit/1.67.0/)

[Park and problem](#park-and-problem) · [Quick start](#quick-start) · [Solution logic](#solution-logic) · [Screenshots](#web-app-screenshots) · [Manager tools](#manager-tools) · [Pricing rules](#pricing-rules) · [Architecture](#system-architecture) · [Data and receipts](#data-and-receipts) · [Verification](#verification) · [Design trade-offs](#design-trade-offs) · [Troubleshooting](#troubleshooting) · [Resources and AI use](#resources-and-ai-use) · [References](#references)

## Park and problem

**Tales of Lanfang** is the theme park concept for this project. Its admissions model includes adult, child, and senior tickets, optional Express Passes, and free wheelchair requests. Visitors buy tickets from a cashier at the park entrance.

At the counter, staff need to quote a price while accounting for the visit date, visitor categories, extras, and overlapping discounts. They also need to catch invalid orders, calculate cash change, and leave a sales record for the manager. The app guides staff through these steps in one checkout so they can give visitors a consistent price and managers can review completed sales.

## Quick start

From the repository root, where `app.py` lives, run the following. The local setup uses Python 3.14.7 and Streamlit 1.67.0.

```console
python -m pip install streamlit==1.67.0
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501) and sign in with an existing demo account from the local `data/accounts.csv`. On Windows, use `py -3` in both commands if that is how you launch Python.

Use the buttons within each page to navigate. The sidebar shows your employee ID and role and provides **Log Out**.

## Solution logic

1. **Check access.** Sign-in loads the employee ID and role into the session. Both Staff and Managers can process sales, while the reporting and account pages require the Manager role.
2. **Validate and price the order.** Check visitor and wheelchair counts, select the rate from the visit date, and calculate the ticket subtotal and Express Pass charges. Evaluate family and group savings, subtract the larger eligible amount, and display the itemised total. Checkout becomes available when the order passes validation.
3. **Confirm payment and record the sale.** Cash confirmation checks that the amount covers the total and calculates change. Selecting a simulated cashless method also enables completion. **Complete Order** saves the transaction under its receipt number, and **Save Receipt** writes a text copy on demand.
4. **Summarise sales.** The dashboard filters saved transactions by sale date, adds revenue and admission counts, and divides revenue by the number of sales to calculate the average transaction value. Express Passes and wheelchairs are excluded from the admission count.

### Cashier workflow

```mermaid
flowchart TD
    login["Log in"] --> account{"Valid credentials?"}
    account -->|"No · Try again"| login
    account -->|"Yes"| order["Enter visit date, ticket quantities, and extras"]
    order --> check{"Order valid?"}
    check -->|"No · Correct the inputs"| order
    check -->|"Yes · Go to Payment"| payment{"Choose payment method"}
    payment -->|"Back to Edit Order"| order
    payment -->|"Cash"| charge["Enter cash received and select Charge"]
    charge --> enough{"Valid amount covers the total?"}
    enough -->|"No · Correct the amount"| charge
    enough -->|"Yes · Show change due"| complete["Select Complete Order"]
    payment -->|"Cashless · Select a simulated method"| complete
    complete --> saved{"Sale recorded?"}
    saved -->|"No · Show error and retry"| complete
    saved -->|"Yes"| success["Show confirmation and receipt number"]
    success -->|"Optional"| receipt["Save Receipt to the receipt folder"]
    success --> nextOrder["Start New Order"]
    receipt --> nextOrder
    nextOrder --> order
```

1. Enter the **Visit Date**, ticket quantities, and any **Express Pass** or wheelchair requirements. Check the **Order Summary**. **Redo order** clears the form.
2. Select **Go to Payment**. For cash, enter the amount received and select **Charge** to see the change or shortfall. If you edit the cash amount, select **Charge** again. For simulated cashless payment, select **VISA Card**, **Mastercard**, **PayNow**, or **PayLah**.
3. Select **Complete Order** to record the sale. Use **Back to Edit Order** before completion to restore the visitor inputs and revise the order.
4. After **Payment Successful!**, select **Save Receipt** to write a text receipt. Select **Start New Order** to clear the checkout for the next visitor.

## Web app screenshots

These screenshots were captured from the running Streamlit app using a demo manager session and sample sales.

### Ticket order

The order screen shows a peak-day quote for two adults, two children, two Express Passes, and one free wheelchair. The **$6.00** family saving brings the total to **$54.00**.

![Ticket order screen with visitor details and an itemised peak-day total of $54.00](docs/screenshots/ticket-order.jpg)

### Cash checkout

The payment screen carries over the **$54.00** order and shows **$6.00** in change after the cashier confirms **$60.00** cash received.

![Payment screen showing $60.00 cash received and $6.00 change on a $54.00 order](docs/screenshots/payment.jpg)

### Manager dashboard

The dashboard shows an inclusive sale-date range, four sales metrics, and the daily revenue trend for the sample transactions.

![Manager dashboard with sale-date filters, revenue and ticket metrics, and a daily revenue chart](docs/screenshots/manager-dashboard.jpg)

## Manager tools

The **Staff** and **Manager** roles can both sell tickets. A manager sees two additional buttons on the main order page.

| Button | What you can do |
| --- | --- |
| 📊 **Manager Dashboard** | Filter sales by an inclusive range of **sale dates**. Review total revenue, transaction count, tickets sold, and average transaction value. View daily or monthly revenue, ticket counts by category, revenue by payment method, and the matching transaction history. |
| 👥 **Manage Accounts** | View existing employee accounts and create a **Staff** account with a full name, a unique username, and a confirmed password of at least two characters. The app assigns the employee ID. Passwords are hidden from the account table. |

Both pages provide **Back to Main Page** to return to ticketing.

## Pricing rules

Prices are in Singapore dollars (SGD). The **visit date** determines the pricing period.

| Item | Off-peak (Mon–Thu) | Peak (Fri–Sun) |
| --- | ---: | ---: |
| Adult ticket | $10.00 | $12.00 |
| Child ticket | $5.00 | $6.00 |
| Senior ticket | $6.00 | $7.00 |
| Express Pass | $8.00 | $12.00 |
| Wheelchair | Free | Free |

An order needs at least one visitor. Children must be accompanied by an adult or senior. An order can include up to two wheelchairs, capped by the visitor count. Choosing **Express Pass** adds one pass per adult and senior.

| Discount | Eligibility | Saving |
| --- | --- | --- |
| Family | Each bundle of two children and two visitors drawn from adults and seniors | $5.00 off-peak or $6.00 peak per bundle |
| Group | At least 10 visitors | 15% of the ticket subtotal before Express Pass charges |

```mermaid
flowchart LR
    visit["Visit date"] --> rates["Peak or off-peak rates"]
    rates --> subtotal["Ticket subtotal"]
    rates --> extras["Express Pass charges"]
    rates --> family["Family saving"]
    quantities["Ticket quantities"] --> subtotal
    quantities --> extras
    selection["Express Pass selected?"] --> extras
    quantities --> family
    quantities --> group["Group saving"]
    subtotal --> group
    family --> best["Largest eligible saving"]
    group --> best
    subtotal --> total["Final total"]
    extras --> total
    best -->|"Subtract"| total
```

### Worked example

An off-peak order for two adults and two children, with Express Pass selected and one wheelchair, costs **$41.00**.

| Line | Calculation | Amount |
| --- | --- | ---: |
| Adult tickets | 2 × $10.00 | $20.00 |
| Child tickets | 2 × $5.00 | $10.00 |
| Express Passes | 2 × $8.00 | $16.00 |
| Wheelchair | 1 × $0.00 | $0.00 |
| Family discount | 1 eligible bundle | −$5.00 |
| **Final total** | | **$41.00** |
| **Change from $50.00** | $50.00 − $41.00 | **$9.00** |

## System architecture

Streamlit handles the screens and session state. The Python modules handle account access, pricing, transaction storage, and reporting.

```mermaid
flowchart TD
    subgraph pages["Streamlit pages"]
        login["Login"]
        order["Ticket order"]
        payment["Payment"]
        dashboard["Manager Dashboard"]
        staff["Manage Accounts"]
    end

    login -->|"Open ticketing after sign-in"| order
    order -->|"Pass checkout via session state"| payment
    order -->|"Manager only"| dashboard
    order -->|"Manager only"| staff

    login --> accounts["Account management"]
    staff -->|"List and create accounts"| accounts
    accounts --> accountCsv[("accounts.csv")]

    order --> pricing["Ticket rules and pricing"]
    order --> summary["Shared order summary"]
    payment --> summary
    payment -->|"Record sale or save receipt"| transactions["Transaction storage"]
    dashboard -->|"Read completed sales"| transactions
    dashboard --> reporting["Sales calculations"]
    transactions --> salesCsv[("transactions.csv")]
    transactions --> receiptFiles[("Receipt text files")]
```

| File | Responsibility |
| --- | --- |
| [app.py](app.py) | Ticket order form, order validation feedback, and navigation. |
| [pages/login.py](pages/login.py) · [account_management.py](account_management.py) | Sign-in, role checks, logout, and account storage. |
| [ticketing.py](ticketing.py) · [order_summary.py](order_summary.py) | Pricing and discount rules, with a shared itemised summary for order and payment. |
| [pages/payment.py](pages/payment.py) · [transactions.py](transactions.py) | Payment selection, cash and change handling, CSV transaction storage, and receipt formatting. |
| [pages/dashboard.py](pages/dashboard.py) · [manage_dashboard.py](manage_dashboard.py) | Sales date filters, metrics, charts, and transaction history. |
| [pages/create_staff.py](pages/create_staff.py) | Manager-only staff account creation and account listing. |
| [.streamlit/config.toml](.streamlit/config.toml) | Hides Streamlit's automatic page navigation. |

### How checkout saves a sale

```mermaid
sequenceDiagram
    actor Cashier
    participant Order as Order page
    participant Session as Streamlit session
    participant Payment as Payment page
    participant Storage as transactions.py
    participant CSV as Transactions CSV
    participant Receipt as Receipt text file

    Cashier->>Order: Go to Payment
    Order->>Session: Store order, calculated totals, and receipt number
    Order->>Payment: Open checkout
    Payment->>Session: Read checkout and cashier ID
    Cashier->>Payment: Select payment and Complete Order
    Payment->>Storage: Save transaction
    Storage->>CSV: Look up receipt number
    alt Receipt number already exists
        CSV-->>Storage: Return matching sale
    else New receipt number
        Storage->>CSV: Append sale
    end
    alt Sale recorded
        Storage-->>Payment: Return transaction
        Payment->>Session: Store transaction and mark payment complete
        Payment-->>Cashier: Show confirmation and receipt number
        opt Cashier selects Save Receipt
            Cashier->>Payment: Save Receipt
            Payment->>Storage: Format and save receipt
            Storage->>Receipt: Write receipt text
        end
    else Save fails
        Storage-->>Payment: Report save error
        Payment-->>Cashier: Show error and allow retry
    end
```

The draft order and calculated totals travel between pages in Streamlit session state. Returning to edit restores the order inputs and clears the payment selection. **Go to Payment** creates a new receipt number for that checkout. A retry of **Complete Order** within the same checkout uses the same receipt number.

## Data and receipts

| Where | What is stored |
| --- | --- |
| [data/accounts.csv](data/accounts.csv) | Employee ID, username, name, password, role, and account creation date. The local demo stores passwords as plain text. Use demo credentials. |
| [data/transactions.csv](data/transactions.csv) | One row per completed sale with the receipt number, sale timestamp, employee ID, visit date, ticket counts by category, discount amount, final total, and payment method. Cash received and change are blank for cashless sales. |
| [receipt/](receipt/) | **Save Receipt** writes `receipt-<receipt_number>.txt` to this folder on the machine running Streamlit. The text includes the cashier ID, sale and visit dates, tickets and extras, totals, payment method, and cash details when applicable. |

### Database diagram

The app stores its records in two CSV files. Each transaction records the signed-in employee's ID, and one employee account can have zero or more transactions. The key labels describe how the app identifies and links records stored as CSV text.

```mermaid
erDiagram
    ACCOUNTS ||--o{ TRANSACTIONS : records

    ACCOUNTS {
        string employee_id PK
        string username UK
        string name
        string password
        string role
        date created_date
    }

    TRANSACTIONS {
        string receipt_number PK
        datetime sold_at
        string employee_id FK
        date visit_date
        int adults
        int children
        int seniors
        decimal discount_amount
        decimal total
        string payment_method
        decimal cash_received "Blank for cashless sales"
        decimal change_due "Blank for cashless sales"
    }
```

The optional receipt text file uses the transaction's `receipt_number` in its filename.

The dashboard groups and filters by the date in `sold_at`, which uses the server's local clock. Ticket prices use `visit_date`. Receipts use the current checkout details alongside the recorded sale.

## Verification

Use the cases below to evaluate the app after completing **Quick start**. Use a disposable copy of the project for checks that create accounts, transactions, or receipts. Leave Express Pass and wheelchairs at their defaults unless a case specifies otherwise.

| Check | Input or action | Expected result |
| --- | --- | --- |
| Peak pricing boundary | Price one adult ticket for a Thursday, then change the visit date to Friday. | The total changes from **$10.00** to **$12.00**. |
| Order validation | Enter one child with no adult or senior. Add one adult and request two wheelchairs. Then remove the child and leave both wheelchairs selected. | Checkout is disabled for the child-only order, enabled for two visitors with two wheelchairs, then disabled when two wheelchairs outnumber one visitor. |
| Group discount threshold | On an off-peak date, increase an order from nine adults to ten. | Nine adults cost **$90.00**. Ten adults qualify for a **$15.00** group discount and cost **$85.00**. |
| Competing discounts | Price six adults and four children on an off-peak date. | The app applies the **$12.00** group saving over the **$10.00** family saving. The final total is **$68.00**. |
| Cash and receipt | Use the **$41.00** worked example. Try **$40.00**, then charge **$50.00**. Complete the order and select **Save Receipt**. | The first amount shows a **$1.00** shortfall. The second shows **$9.00** change. Exactly one CSV row matches the receipt number, and the receipt file shows the same total and change. |
| Role enforcement | Sign in as Staff and try to open **Manager Dashboard** or **Manage Accounts** directly. Repeat as a Manager. | The Staff account is denied access. The Manager can open both pages. |
| Sales reporting | Record the worked-example sale in an empty transaction file and use a visit date different from the sale date. In the manager dashboard, set both date filters to the sale date. | The report shows **1 transaction**, **4 tickets**, and **$41.00** for both total revenue and average transaction value. The same record appears in the transaction history. |

## Design trade-offs

| Design | Benefit for the demo | Next improvement |
| --- | --- | --- |
| Pricing functions live in `ticketing.py`, separate from the Streamlit screens. | Pricing, validation, and discount rules can be checked with ordinary Python inputs. | Turn the boundary cases above into automated unit tests and use Streamlit's `AppTest` for navigation and role checks. |
| Draft orders use session state, and completed sales use CSV. | Cashiers can edit an in-progress order and managers can inspect completed sales in a readable file. | Move account and sales records to SQLite and use database constraints and transactions to enforce unique IDs and consistent writes across cashier sessions. |
| Receipts combine the saved sale with the active checkout's itemised details. | The cashier can save a receipt immediately after checkout. | Persist the quantities, unit prices, and charges for each line item so staff can reprint historical receipts from stored sale data. |
| Demo credentials use plain-text storage and cashless payments are simulated. | Reviewers can exercise login and checkout locally. | Before real deployment, hash passwords with Argon2id and integrate provider-confirmed payment results. |

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| **Go to Payment** is disabled | Resolve the order warnings. For example, a child-only order needs an adult or senior. |
| Payment says **Please create an order first.** | Start from the main order page and select **Go to Payment** in the same session. |
| **Complete Order** is disabled | Select a cashless method or enter sufficient cash and select **Charge**. |
| The manager buttons are missing | Sign in with an account whose role is `Manager`. |
| The app cannot save the sale or receipt | Run from the repository root and check write access to `data/` and `receipt/`. Close the target file if another app has locked it, then retry the corresponding button. |

## Resources and AI use

| Resource | How it was used |
| --- | --- |
| Python and its standard library | Implemented order validation, pricing and discounts, date handling, receipt numbers, CSV records, and text receipts. |
| Streamlit and its documentation | Built the multipage cashier and manager interfaces. Session State carries login and checkout data across pages, and Streamlit charts display sales trends. |
| GitHub READMEs and Mermaid | The Streamlit and Ruff repositories informed the README layout and badges. Mermaid was used to document the workflow, pricing, architecture, checkout sequence, and relationship between accounts and transactions. |
| OpenAI Codex | Helped draft and revise this README and its diagrams, check descriptions and examples against the source code, and capture screenshots from the running app with demo data. |

## References

- Python's `DictReader` and `DictWriter` for reading and writing account and sales records. [Python CSV documentation](https://docs.python.org/3.14/library/csv.html)
- Streamlit session state for preserving the checkout across pages. [Streamlit Session State guide](https://docs.streamlit.io/develop/concepts/architecture/session-state)
- Streamlit's client configuration for sidebar navigation. [Streamlit configuration reference](https://docs.streamlit.io/develop/api-reference/configuration/config.toml#client)
- Streamlit's testing API for future multipage and role checks. [Streamlit AppTest documentation](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest)
- Diagram rendering on GitHub and the notation used in the database diagram. [GitHub diagram guide](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-diagrams) · [Mermaid entity-relationship diagrams](https://mermaid.js.org/syntax/entityRelationshipDiagram.html)
- SQLite transactions for the proposed migration from CSV storage. [SQLite transaction documentation](https://www.sqlite.org/lang_transaction.html)
- Password hashing guidance for a production version. [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- README layout and badge examples. [Streamlit repository](https://github.com/streamlit/streamlit) · [Ruff repository](https://github.com/astral-sh/ruff)
