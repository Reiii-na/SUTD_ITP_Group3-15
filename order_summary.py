import streamlit as st

def display_order_summary(receipt):
    with st.container(border=True):
        st.subheader("Order Summary")
        st.caption(f'{receipt["ticket_type"].title()} Tickets')

        for item, quantity, unit_price, line_cost in receipt["lines"]:
            details, amount = st.columns([3, 2], wrap=False)
            with details.container(gap=None):
                st.markdown(f"**{item}**")
                st.caption(f"{quantity} × ${unit_price:,.2f} each")
            amount.markdown(f"**${line_cost:,.2f}**", text_alignment="right")

        st.divider()

        totals = (
            ("Tickets Subtotal", f'${receipt["tickets_subtotal"]:,.2f}'),
            ("Express Pass", f'${receipt["express_cost"]:,.2f}'),
            ("**Base Total**", f'**${receipt["base_total"]:,.2f}**'),
            (
                f'Discount ({receipt["discount_name"]})',
                f':green[−${receipt["discount_amount"]:,.2f}]',
            ),
        )
        with st.container(gap="xsmall"):
            for label, value in totals:
                label_column, amount_column = st.columns([3, 2], wrap=False)
                label_column.markdown(label)
                amount_column.markdown(value, text_alignment="right")

        st.metric("Final Total", f'${receipt["final_total"]:,.2f}', border=True)