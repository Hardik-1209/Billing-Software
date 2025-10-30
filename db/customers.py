import sqlite3

def get_connection():
    return sqlite3.connect("billing.db")

def add_customer(name, phone, email=None):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)", (name, phone, email))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error adding customer:", e)
        return False

def edit_customer(customer_id, name, phone, email=None):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE customers SET name=?, phone=?, email=? WHERE id=?", (name, phone, email, customer_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error editing customer:", e)
        return False

def delete_customer(customer_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM customers WHERE id=?", (customer_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error deleting customer:", e)
        return False

def get_all_customers():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers")
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print("Error fetching customers:", e)
        return []

def get_customer_by_id(customer_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id=?", (customer_id,))
        row = cur.fetchone()
        conn.close()
        return row
    except Exception as e:
        print("Error fetching customer:", e)
        return None 