import sqlite3

def get_connection():
    return sqlite3.connect("billing.db")

def add_invoice(customer_id, date, total, tax, discount):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO invoices (customer_id, date, total, tax, discount) VALUES (?, ?, ?, ?, ?)", (customer_id, date, total, tax, discount))
        invoice_id = cur.lastrowid
        conn.commit()
        conn.close()
        return invoice_id
    except Exception as e:
        print("Error adding invoice:", e)
        return None

def get_all_invoices():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM invoices")
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print("Error fetching invoices:", e)
        return []

def get_invoice_by_id(invoice_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM invoices WHERE id=?", (invoice_id,))
        row = cur.fetchone()
        conn.close()
        return row
    except Exception as e:
        print("Error fetching invoice:", e)
        return None

def add_invoice_item(invoice_id, product_id, quantity, price):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO invoice_items (invoice_id, product_id, quantity, price) VALUES (?, ?, ?, ?)", (invoice_id, product_id, quantity, price))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error adding invoice item:", e)
        return False

def get_invoice_items(invoice_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM invoice_items WHERE invoice_id=?", (invoice_id,))
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print("Error fetching invoice items:", e)
        return [] 