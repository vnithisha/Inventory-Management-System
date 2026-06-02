import streamlit as st
import pandas as pd
import psycopg2

from db_functions import *

# Connect to PostgreSQL
client = connect_to_postgresql()
cursor = client.cursor()  # ✅ Added!

# sidebar
st.sidebar.title("Inventory Management Dashboard")
option = st.sidebar.radio("Select Option:", ["Basis Information", "Operational Tasks"])

# main space
st.title("Supply chain management dashboard")
client = connect_to_postgresql()

# ---------------- Basic Information Page ---------------
if option == "Basis Information":
    st.header("Basic metrics")

    # get basic info from bigquery
    basic_info = get_basic_info(client)

    # display metrics
    col1, col2, col3 = st.columns(3)
    cols = [col1, col2, col3]
    keys = list(basic_info.keys())
    for i in range(3):
        cols[i].metric(
            label = keys[i], value = basic_info[keys[i]])

    cols = st.columns(3)
    for i in range(3,6):
        cols[i-3].metric(label = keys[i], value = basic_info[keys[i]])

    st.divider()

    # fetch and display detailed tables
    tables = get_additional_tables(client)
    for label, data in tables.items():
        st.header(label)
        df = pd.DataFrame(data)
        st.dataframe(df)
        st.divider()

elif option == "Operational Tasks":
    st.header("Operational Tasks")
    selected_task = st.selectbox("Choose a Task", ['Add new product', "Product history", "Place reorder", "Receive reorder" ])
    if selected_task == 'Add new product':
        st.header("Add new product")
        categories = get_categories(cursor)
        suppliers = get_suppliers(cursor)

        with st.form("Add_product_form"):
            product_name = st.text_input("Product Name")
            product_category = st.selectbox("Category", categories)
            product_price = st.number_input("Price", min_value=0, step=1)
            product_stock = st.number_input("Stock Quantity", min_value=0, step=1)
            product_level = st.number_input("Level", min_value=0, step=1)

            supplier_ids = [s[0] for s in suppliers]
            supplier_names = [s[1] for s in suppliers]

            supplier_id = st.selectbox(
                "Supplier",
                options=supplier_ids,
                format_func=lambda x: supplier_names[supplier_ids.index(x)]  # ✅ shows name not index
            )

            submitted = st.form_submit_button("Add Product")

            if submitted:
                if not product_name:
                    st.error("Please enter a product name")
                else:
                    try:
                        add_new_manual_id(client,
                                          product_name,
                                          product_category,
                                          product_price,
                                          product_stock,
                                          product_level,
                                          supplier_id)
                        st.success("Product added successfully")
                    except Exception as e:
                        st.error(f"error adding the product: {e}")

# ----------------------------- product History ---------------------

    if selected_task == 'Product history':
        st.header("📊 Product History")

        #get products list
        products = get_all_products(cursor)
        product_names = [p[1] for p in products]
        product_ids = [p[0] for p in products]
        selected_product_name = st.selectbox("Select a product", options=product_names)
        if selected_product_name:
            selected_product_id = product_ids[product_names.index(selected_product_name)]
            history_data = get_product_history(cursor, selected_product_id)
            if history_data:
                df = pd.DataFrame(pd.DataFrame(history_data, columns=['product_id', 'record_type', 'record_date', 'quantity', 'change_type', 'supplier_id']))
                st.dataframe(df)
            else:
                st.info('No history found for this product.')

# ----------------------------- place reorder ---------------------
    if selected_task == 'Place reorder':
        st.header("🛒 Place Reorder")
        products = get_all_products(cursor)   # fetch all products list
        product_names = [p[1] for p in products]
        product_ids = [p[0] for p in products]
        selected_product_name = st.selectbox("Select a product", options=product_names)
        reorder_quantity = st.number_input("Quantity", min_value=1, step=1)
        if st.button("Reorder"):
            if not selected_product_name:
                st.error("Please select a product name")
            elif reorder_quantity < 0:
                st.error("Please enter a positive quantity")
            else:
                selected_product_id = product_ids[product_names.index(selected_product_name)]
                try:
                    place_reorder(cursor, client, selected_product_id, reorder_quantity)
                    st.success(f"Order placed for {selected_product_name} with quantity {reorder_quantity}")
                except Exception as e:
                    st.error(f"error reordering the product: {e}")

# ----------------------------- receiving an order ---------------------
    if selected_task == 'Receive reorder':
        st.header("🚚 Receive Reorder")
        # fetch orders in ordered stage
        pending_reorders = get_pending_reorders(cursor)
        if not pending_reorders:
            st.info("No pending reorders")
        else:
            reorder_ids = [r['reorder_id'] for r in pending_reorders]
            reorder_labels = [f"ID {r['reorder_id']} - {r['product_name']}" for r in pending_reorders]
            selected_label = st.selectbox("Select Reorder to mark As Received", options=reorder_labels)

            if selected_label:
                selected_reorder_id = reorder_ids[reorder_labels.index(selected_label)]

                if st.button("Mark as Received"):
                    try:
                        mark_reorder_as_received(cursor, conn, selected_reorder_id)
                        st.success(f"Reorder ID {selected_reorder_id} marked as received")
                    except Exception as e:
                        st.error(f"Erroe {e}")