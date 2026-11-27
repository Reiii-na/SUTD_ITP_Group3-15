import streamlit as st


# def display_order_summary(receipt):

#     st.subheader("Order Summary")

#     st.caption(f'{receipt["ticket_type"].title()} Tickets')

#     st.divider()

#     # Display itemised receipt
#     for item, quantity, unit_price, line_cost in receipt["lines"]:

#         st.write(f"{item} x {quantity}")
#         st.caption(f"${unit_price:.2f} each")
#         st.write(f"**${line_cost:.2f}**")

#     st.divider()

#     # Display totals
#     st.write(f'Tickets Subtotal: ${receipt["tickets_subtotal"]:.2f}')

#     st.write(f'Express Pass: ${receipt["express_cost"]:.2f}')

#     st.write(f'Base Total: ${receipt["base_total"]:.2f}')

#     st.write(
#         f'Discount ({receipt["discount_name"]}): '
#         f'- ${receipt["discount_amount"]:.2f}'
#     )

#     st.divider()

#     st.subheader(f'Final Total: ${receipt["final_total"]:.2f}')

def display_order_summary(receipt):

    st.subheader("Order Summary")
    st.caption(f'{receipt["ticket_type"].title()} Tickets')

    st.divider()

    # Display itemised receipt
    for item, quantity, unit_price, line_cost in receipt["lines"]:

        item_col, price_col = st.columns([3, 1])

        with item_col:
            st.write(f"**{item} x {quantity}**")
            st.caption(f"${unit_price:.2f} each")

        with price_col:
            st.write(f"**${line_cost:.2f}**")

    st.divider()

    # Tickets Subtotal
    label_col, price_col = st.columns([3, 1])

    with label_col:
        st.write("Tickets Subtotal")

    with price_col:
        st.write(f'${receipt["tickets_subtotal"]:.2f}')

    # Express Pass
    label_col, price_col = st.columns([3, 1])

    with label_col:
        st.write("Express Pass")

    with price_col:
        st.write(f'${receipt["express_cost"]:.2f}')

    # Base Total
    label_col, price_col = st.columns([3, 1])

    with label_col:
        st.write("**Base Total**")

    with price_col:
        st.write(f'**${receipt["base_total"]:.2f}**')

    # Discount
    label_col, price_col = st.columns([3, 1])

    with label_col:
        st.markdown(f':green[Discount ({receipt["discount_name"]})]')

    with price_col:
        st.markdown(f':green[-${receipt["discount_amount"]:.2f}]')

    st.divider()

    # Final Total
    label_col, price_col = st.columns([2, 1])

    with label_col:
        st.subheader("Final Total")

    with price_col:
        st.subheader(f':green[${receipt["final_total"]:.2f}]')