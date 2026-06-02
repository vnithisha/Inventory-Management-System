import streamlit as st
st.set_page_config(
    page_title="Inventory Management Dashboard",
    page_icon="📦",
    layout="wide"
)
st.markdown("""
<h1 style='text-align: center; color: #2E86C1;'>
📦 Supply Chain Management Dashboard
</h1>
<p style='text-align: center; color: gray;'>
Monitor Inventory • Manage Reorders • Track Shipments
</p>
""", unsafe_allow_html=True)
import psycopg2
from sqlalchemy import create_engine
import pandas as pd

def connect_to_postgresql():
    conn = psycopg2.connect(
        host="localhost",
        port=5433,
        database="operations",
        user="postgres",
        password="nithisha24"
    )
    return conn

def get_engine():
    engine = create_engine('postgresql+psycopg2://postgres:nithisha24@localhost:5433/operations')
    return engine

def get_basic_info(conn):
    cursor = conn.cursor()  # ✅ defined inside function
    queries = {
        "Total Suppliers": "SELECT COUNT(*) AS count FROM suppliers",
        "Total Products": "SELECT COUNT(*) AS count FROM products",
        "Total Categories Dealing": "SELECT COUNT(DISTINCT category) AS count FROM products",
        "Total Sale Value (Last 3 Months)": """
            SELECT ROUND(SUM(ABS(se.change_quantity) * p.price), 2)
            FROM stock_entries se
            JOIN products p ON se.product_id = p.product_id
            WHERE se.change_type = 'Sale'
            AND se.entry_date >= (
                SELECT MAX(entry_date) - INTERVAL '3 months' FROM stock_entries)
        """,
        "Total Restock Value (Last 3 Months)": """
            SELECT ROUND(SUM(se.change_quantity * p.price), 2)
            FROM stock_entries se
            JOIN products p ON se.product_id = p.product_id
            WHERE se.change_type = 'Restock'
            AND se.entry_date >= (
                SELECT MAX(entry_date) - INTERVAL '3 months' FROM stock_entries)
        """,
        "Below Reorder & No Pending Reorders": """
            SELECT COUNT(*)
            FROM products p
            WHERE p.stock_quantity < p.reorder_level
            AND p.product_id NOT IN (
                SELECT DISTINCT product_id FROM reorders WHERE status = 'Pending')
        """
    }
    results = {}
    for label, query in queries.items():
        cursor.execute(query)
        row = cursor.fetchone()
        results[label] = row[0]
    return results

def get_additional_tables(conn):
    cursor = conn.cursor()  # ✅ defined inside function
    queries = {
        "Suppliers Contact Details": "SELECT supplier_name, contact_name, email_id, phone FROM suppliers",
        "Products with Supplier and Stock": """
            SELECT p.product_name, s.supplier_name, p.stock_quantity, p.reorder_level
            FROM products p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            ORDER BY p.product_name ASC
        """,
        "Products Needing Reorder": """
            SELECT product_name, stock_quantity, reorder_level
            FROM products
            WHERE stock_quantity <= reorder_level
        """
    }

    tables = {}

    for label, query in queries.items():
        cursor.execute(query)
        rows = cursor.fetchall()
        # Get column names
        columns = [desc[0] for desc in cursor.description]
        # Create dataframe
        tables[label] = pd.DataFrame(rows, columns=columns)
    return tables

def get_categories(cursor):
    cursor.execute("SELECT DISTINCT category FROM products ORDER BY category ASC")
    rows = cursor.fetchall()
    return [row[0] for row in rows]

def get_suppliers(cursor):
    cursor.execute("SELECT supplier_id, supplier_name FROM suppliers ORDER BY supplier_name ASC")
    return cursor.fetchall()

def add_new_manual_id(conn, p_name, p_category, p_price, p_stock, p_reorder, p_supplier):
    cursor = conn.cursor()  # ✅ conn is first parameter
    proc_call = "CALL AddNewProductManualID(%s, %s, %s, %s, %s, %s)"
    params = (p_name, p_category, p_price, p_stock, p_reorder, p_supplier)
    cursor.execute(proc_call, params)
    conn.commit()

def get_all_products(cursor):
    cursor.execute("select product_id, product_name from products order by product_name asc ")
    return cursor.fetchall()

def get_product_history(cursor, product_id):
    query = "select * from product_inventory_history where product_id= %s order by record_date Desc"
    cursor.execute(query, (product_id,))
    return cursor.fetchall()

def place_reorder(cursor, conn, product_id, reorder_quantity):
    query = """insert into reorders(reorder_id, product_id, reorder_quantity, reorder_date, status)
    select COALESCE(MAX(reorder_id), 0) + 1, %s, %s, CURRENT_DATE, 'Ordered' from reorders"""
    cursor.execute(query, (product_id, reorder_quantity))
    conn.commit()

def get_pending_reorders(cursor):
    query = cursor.execute("""
        select r.reorder_id, p.product_name from reorders r join products p on r.product_id = p.product_id""")
    cursor.fetchall()

def mark_reorder_as_received(cursor, conn, reorder_id):
    cursor.callproc("mark_reorder_as_received", [reorder_id])
    conn.commit()
if __name__ == "__main__":
    conn = connect_to_postgresql()
    print("✅ Connected to PostgreSQL!")
    conn.close()