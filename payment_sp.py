"""Tales of Lanfang – ticketing counter payment screen (Streamlit prototype).

Run:  pip install -r requirements.txt && streamlit run app.py
"""
from decimal import Decimal, InvalidOperation

import streamlit as st

try:  # live, per-keystroke text box. Falls back to st.text_input (updates on Enter).
    from st_keyup import st_keyup
except ImportError:
    st_keyup = None

st.set_page_config(page_title="Tales of Lanfang – Payment", page_icon="🏛️", layout="wide")

# ---------------------------------------------------------------- sample data
ITEMS = [("Adult", 2, Decimal("10")), ("Child", 2, Decimal("5"))]
DISCOUNT = Decimal("5")
SUBTOTAL = sum(q * p for _, q, p in ITEMS)
TOTAL = SUBTOTAL - DISCOUNT

METHODS = {
    "Cards": ["Visa", "Mastercard", "American Express", "UnionPay", "JCB", "NETS"],
    "Wallets": ["Apple Pay", "Google Pay", "Samsung Pay"],
    "QR": ["PayNow", "PayLah!", "NETS QR", "GrabPay", "ShopeePay", "Alipay",
           "WeChat Pay", "FavePay", "UnionPay QR"],
    "Other": ["EZ-Link", "NETS FlashPay", "Atome", "Grab PayLater"],
}
HOW = {
    "Cards": "Tap, insert or swipe the card on the terminal.",
    "Wallets": "Customer holds phone or watch to the terminal.",
    "QR": "Show the QR code. Customer scans and confirms on their phone.",
    "Other": "Charge the amount on the terminal.",
}
GROUP_OF = {m: g for g, ms in METHODS.items() for m in ms}

# ---------------------------------------------------------------- state
ss = st.session_state
ss.setdefault("method", "Cash")   # "Cash" is the default, no button needed
ss.setdefault("paid", False)
ss.setdefault("cash_n", 0)        # bumping this resets the cash box
ss.setdefault("cash_seed", "")
ss.setdefault("last_cash", "")


def pick(name: str) -> None:
    """Choose a cashless method (tap it again to go back to cash). Clears the cash box."""
    ss.method = "Cash" if ss.method == name else name
    ss.cash_seed = ""
    ss.cash_n += 1


def quick(value) -> None:
    ss.method = "Cash"
    ss.cash_seed = str(value)
    ss.cash_n += 1


def finish() -> None:
    ss.paid = True


def reset() -> None:
    ss.method, ss.paid, ss.cash_seed, ss.last_cash = "Cash", False, "", ""
    ss.cash_n += 1


def parse(text: str):
    try:
        v = Decimal(text.strip())
    except InvalidOperation:
        return None
    if not v.is_finite() or v < 0:
        return None
    return v.quantize(Decimal("0.01"))


money = lambda d: f"${d:,.2f}"

# ---------------------------------------------------------------- style
st.markdown(
    """<style>
.due{font:600 2.6rem Georgia,serif;color:#74c47a;line-height:1.1;margin-bottom:.6rem}
.rcpt{background:#0f0e0d;color:#f2ede4;border:1px solid #36322c;border-radius:14px;padding:20px}
.rcpt h4{font:600 1.1rem Georgia,serif;text-align:center;margin:0}
.rcpt .sub{text-align:center;color:#9b948a;font-size:.85rem;margin-bottom:12px}
.rcpt .r{display:flex;justify-content:space-between;padding:4px 0}
.rcpt .m{color:#9b948a}.rcpt .d{color:#74c47a}
.rcpt .t{font:600 1.4rem Georgia,serif;padding:6px 0}
.rcpt hr{border:0;border-top:1px dashed #36322c;margin:10px 0}
.rcpt .ok{display:flex;gap:10px;align-items:center;justify-content:center;background:#2f8a3b;
  color:#fff;font-weight:700;border-radius:10px;padding:12px;margin:-6px -6px 14px}
.rcpt .ok span{width:26px;height:26px;border-radius:50%;background:#fff;color:#2f8a3b;
  display:inline-grid;place-items:center}
</style>""",
    unsafe_allow_html=True,
)

st.markdown("## 🏛️ Tales of Lanfang")
st.caption("Ticketing counter · Payment")

left, right = st.columns([1.1, 0.9], gap="large")

# ---------------------------------------------------------------- left: payment
with left:
    st.markdown("##### Amount payable")
    st.markdown(f"<div class='due'>{money(TOTAL)}</div>", unsafe_allow_html=True)

    if ss.paid:
        cash_txt = ss.last_cash
        st.caption("Payment locked. Start a new order to change it.")
    else:
        label, key = "Cash received ($)", f"cash_{ss.cash_n}"
        if st_keyup:
            cash_txt = st_keyup(label, value=ss.cash_seed, key=key, placeholder="0.00", debounce=0)
        else:
            cash_txt = st.text_input(label, value=ss.cash_seed, key=key, placeholder="0.00")
        ss.last_cash = cash_txt or ""
        # typing in the cash box means the customer is paying cash
        if cash_txt and ss.method != "Cash":
            ss.method = "Cash"

        notes = [v for v in (5, 10, 20, 50, 100) if v >= TOTAL]
        cols = st.columns(len(notes) + 1)
        cols[0].button(f"Exact {money(TOTAL)}", key="q_exact", on_click=quick, args=(TOTAL,),
                       use_container_width=True)
        for c, v in zip(cols[1:], notes):
            c.button(f"${v}", key=f"q_{v}", on_click=quick, args=(v,), use_container_width=True)

    cash_val = parse(cash_txt or "")

    if ss.method == "Cash" and not ss.paid:
        if cash_val is None:
            st.info("Enter the cash received")
        elif cash_val >= TOTAL:
            st.success(f"Change to return: **{money(cash_val - TOTAL)}**")
        else:
            st.error(f"Short by: **{money(TOTAL - cash_val)}**")

    st.divider()
    for group, names in METHODS.items():
        st.caption(group)
        for i in range(0, len(names), 4):
            row = st.columns(4)
            for col, name in zip(row, names[i:i + 4]):
                col.button(name, key=f"m_{name}", on_click=pick, args=(name,),
                           type="primary" if ss.method == name else "secondary",
                           use_container_width=True, disabled=ss.paid)

    if ss.method != "Cash" and not ss.paid:
        st.info(f"**{ss.method}** – {HOW[GROUP_OF[ss.method]]}")

# ---------------------------------------------------------------- right: receipt
ready = (cash_val is not None and cash_val >= TOTAL) if ss.method == "Cash" else True

with right:
    h = ""
    if ss.paid:
        h += "<div class='ok'><span>✓</span>Payment is successful</div>"
    h += "<h4>ORDER RECEIPT</h4><div class='sub'>Off-peak · Sample order</div>"
    for name, qty, price in ITEMS:
        h += f"<div class='r'><span>{name} × {qty}</span><span>{money(qty * price)}</span></div>"
    h += "<hr>"
    h += f"<div class='r'><span>Subtotal</span><span>{money(SUBTOTAL)}</span></div>"
    h += f"<div class='r d'><span>Family discount</span><span>−{money(DISCOUNT)}</span></div><hr>"
    h += f"<div class='r t'><span>Total</span><span>{money(TOTAL)}</span></div><hr>"
    h += "<div class='r m'><span>Payment details</span></div>"
    h += f"<div class='r'><span>Method</span><span>{ss.method}</span></div>"
    if ss.method == "Cash":
        h += f"<div class='r'><span>Cash received</span><span>{money(cash_val) if cash_val is not None else '—'}</span></div>"
        if cash_val is None:
            h += "<div class='r'><span>Change</span><span>—</span></div>"
        elif cash_val >= TOTAL:
            h += f"<div class='r'><span>Change</span><span class='d'>{money(cash_val - TOTAL)}</span></div>"
        else:
            h += f"<div class='r'><span>Still to pay</span><span style='color:#ee7f6c'>{money(TOTAL - cash_val)}</span></div>"
    h += "<hr><div class='sub' style='margin:0'>Thank you for visiting!</div>"
    st.markdown(f"<div class='rcpt'>{h}</div>", unsafe_allow_html=True)

    if ss.paid:
        st.button("Start new order", key="new", on_click=reset, type="primary", use_container_width=True)
    else:
        st.button("Payment has completed" if ready else "Awaiting payment", key="done",
                  on_click=finish, disabled=not ready, type="primary", use_container_width=True)

st.caption("Working interface prototype with sample ticket data. No actual payment is processed.")