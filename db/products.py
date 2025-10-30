import sqlite3

def get_connection():
    return sqlite3.connect("billing.db")

def add_product(name, price, quantity):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)", (name, price, quantity))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error adding product:", e)
        return False

def edit_product(product_id, name, price, quantity):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE products SET name=?, price=?, quantity=? WHERE id=?", (name, price, quantity, product_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error editing product:", e)
        return False

def delete_product(product_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM products WHERE id=?", (product_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error deleting product:", e)
        return False

def get_all_products():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products")
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception as e:
        print("Error fetching products:", e)
        return []

def get_product_by_id(product_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products WHERE id=?", (product_id,))
        row = cur.fetchone()
        conn.close()
        return row
    except Exception as e:
        print("Error fetching product:", e)
        return None

def decrease_stock(product_id, quantity):
    try:
        conn = get_connection()
        cur = conn.cursor()
        # Get current stock
        cur.execute("SELECT quantity FROM products WHERE id=?", (product_id,))
        row = cur.fetchone()
        if not row:
            conn.close()
            return False
        current_qty = row[0]
        if current_qty < quantity:
            conn.close()
            return False  # Not enough stock
        new_qty = current_qty - quantity
        cur.execute("UPDATE products SET quantity=? WHERE id=?", (new_qty, product_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error decreasing stock:", e)
        return False

def get_stock(product_id):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT quantity FROM products WHERE id=?", (product_id,))
        row = cur.fetchone()
        conn.close()
        if row:
            return row[0]
        return None
    except Exception as e:
        print("Error getting stock:", e)
        return None

def set_product_barcode(product_id, barcode):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE products SET barcode=? WHERE id=?", (barcode, product_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("Error setting barcode:", e)
        return False

def get_product_by_barcode(barcode):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM products WHERE barcode=?", (barcode,))
        row = cur.fetchone()
        conn.close()
        return row
    except Exception as e:
        print("Error fetching product by barcode:", e)
        return None 