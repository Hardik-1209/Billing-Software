import tkinter as tk
from tkinter import ttk, messagebox
from db import customers as db_customers, products as db_products, invoices as db_invoices
from invoices.pdf_export import export_invoice_to_pdf
from utils import validation
from datetime import datetime
import pywhatkit
import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
import pyautogui
import time

class InvoicesTab:
    def __init__(self, parent, app=None):
        self.app = app
        self.frame = ttk.Frame(parent)
        self.selected_customer_id = None
        self.selected_product_id = None
        self.invoice_items = []  # List of dicts: {id, name, price, quantity}
        self.setup_ui()
        self.load_customers()
        self.load_products()
        self.load_invoices()

    def setup_ui(self):
        # Top: Customer selection
        customer_frame = ttk.LabelFrame(self.frame, text="Select Customer")
        customer_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(customer_frame, text="Customer:").grid(row=0, column=0, padx=5, pady=5)
        self.customer_var = tk.StringVar()
        self.customer_combo = ttk.Combobox(customer_frame, textvariable=self.customer_var, state="readonly", width=40)
        self.customer_combo.grid(row=0, column=1, padx=5, pady=5)
        self.customer_combo.bind("<<ComboboxSelected>>", self.on_customer_select)

        # Product selection
        product_frame = ttk.LabelFrame(self.frame, text="Add Product to Invoice")
        product_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(product_frame, text="Product:").grid(row=0, column=0, padx=5, pady=5)
        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(product_frame, textvariable=self.product_var, state="readonly", width=30)
        self.product_combo.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(product_frame, text="Quantity:").grid(row=0, column=2, padx=5, pady=5)
        self.product_qty_var = tk.StringVar(value="1")
        ttk.Entry(product_frame, textvariable=self.product_qty_var, width=8).grid(row=0, column=3, padx=5, pady=5)
        # Per-item discount fields
        ttk.Label(product_frame, text="Discount %:").grid(row=0, column=4, padx=5, pady=5)
        self.item_discount_pct_var = tk.StringVar(value="0")
        ttk.Entry(product_frame, textvariable=self.item_discount_pct_var, width=6).grid(row=0, column=5, padx=5, pady=5)
        ttk.Label(product_frame, text="Discount ₹:").grid(row=0, column=6, padx=5, pady=5)
        self.item_discount_amt_var = tk.StringVar(value="0")
        ttk.Entry(product_frame, textvariable=self.item_discount_amt_var, width=8).grid(row=0, column=7, padx=5, pady=5)
        ttk.Button(product_frame, text="Add Item", command=self.add_item).grid(row=0, column=8, padx=10)

        # Invoice Items List
        items_frame = ttk.LabelFrame(self.frame, text="Invoice Items")
        items_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("name", "price", "quantity", "disc%", "disc₹", "total")
        self.items_tree = ttk.Treeview(items_frame, columns=columns, show="headings", selectmode="browse")
        self.items_tree.heading("name", text="Product")
        self.items_tree.heading("price", text="Price")
        self.items_tree.heading("quantity", text="Quantity")
        self.items_tree.heading("disc%", text="Disc %")
        self.items_tree.heading("disc₹", text="Disc ₹")
        self.items_tree.heading("total", text="Total")
        self.items_tree.column("name", width=200)
        self.items_tree.column("price", width=100, anchor="e")
        self.items_tree.column("quantity", width=80, anchor="center")
        self.items_tree.column("disc%", width=70, anchor="center")
        self.items_tree.column("disc₹", width=80, anchor="center")
        self.items_tree.column("total", width=120, anchor="e")
        self.items_tree.pack(fill="both", expand=True)
        ttk.Button(items_frame, text="Remove Selected Item", command=self.remove_item).pack(pady=5)

        # Tax/Discount/Total
        calc_frame = ttk.Frame(self.frame)
        calc_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(calc_frame, text="GST %:").grid(row=0, column=0, padx=5, pady=5)
        self.tax_var = tk.StringVar(value="0")
        ttk.Entry(calc_frame, textvariable=self.tax_var, width=8).grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(calc_frame, text="Discount:").grid(row=0, column=2, padx=5, pady=5)
        self.discount_var = tk.StringVar(value="0")
        ttk.Entry(calc_frame, textvariable=self.discount_var, width=8).grid(row=0, column=3, padx=5, pady=5)
        ttk.Label(calc_frame, text="Total:").grid(row=0, column=4, padx=5, pady=5)
        self.total_var = tk.StringVar(value="0.00")
        ttk.Label(calc_frame, textvariable=self.total_var, width=12, relief="sunken").grid(row=0, column=5, padx=5, pady=5)
        ttk.Button(calc_frame, text="Preview Invoice", command=self.preview_invoice).grid(row=0, column=6, padx=10)
        ttk.Button(calc_frame, text="Save & Export PDF", command=self.save_invoice).grid(row=0, column=7, padx=10)

        # Invoice List (bottom)
        invoice_list_frame = ttk.LabelFrame(self.frame, text="Saved Invoices")
        invoice_list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("id", "customer", "date", "total")
        self.invoice_tree = ttk.Treeview(invoice_list_frame, columns=columns, show="headings", selectmode="browse")
        self.invoice_tree.heading("id", text="ID")
        self.invoice_tree.heading("customer", text="Customer")
        self.invoice_tree.heading("date", text="Date")
        self.invoice_tree.heading("total", text="Total")
        self.invoice_tree.column("id", width=50, anchor="center")
        self.invoice_tree.column("customer", width=200)
        self.invoice_tree.column("date", width=120, anchor="center")
        self.invoice_tree.column("total", width=100, anchor="e")
        self.invoice_tree.pack(fill="both", expand=True)
        ttk.Button(invoice_list_frame, text="Export Selected Invoice to PDF", command=self.export_selected_invoice).pack(pady=5)
        # Send to WhatsApp button
        ttk.Button(invoice_list_frame, text="Send to WhatsApp", command=self.send_selected_invoice_whatsapp).pack(pady=5)

    def load_customers(self):
        customers = db_customers.get_all_customers()
        self.customer_map = {f"{c[1]} ({c[2]})": c[0] for c in customers}
        self.customer_combo['values'] = list(self.customer_map.keys())

    def load_products(self):
        products = db_products.get_all_products()
        self.product_map = {f"{p[1]} (₹{p[2]:.2f})": (p[0], p[1], p[2]) for p in products}
        self.product_combo['values'] = list(self.product_map.keys())

    def add_item(self):
        product_label = self.product_var.get()
        qty = self.product_qty_var.get().strip()
        disc_pct = self.item_discount_pct_var.get().strip()
        disc_amt = self.item_discount_amt_var.get().strip()
        if not product_label or product_label not in self.product_map:
            messagebox.showerror("Validation Error", "Select a product.")
            return
        if not validation.valid_quantity(qty) or int(qty) < 1:
            messagebox.showerror("Validation Error", "Enter a valid quantity (>=1).")
            return
        try:
            disc_pct_val = float(disc_pct)
        except ValueError:
            disc_pct_val = 0
        try:
            disc_amt_val = float(disc_amt)
        except ValueError:
            disc_amt_val = 0
        prod_id, name, price = self.product_map[product_label]
        # Check available stock
        available_stock = db_products.get_stock(prod_id)
        if available_stock is not None:
            # Calculate total quantity in invoice for this product
            current_qty_in_invoice = 0
            for item in self.invoice_items:
                if item['id'] == prod_id:
                    current_qty_in_invoice = item['quantity']
                    break
            requested_qty = int(qty) + current_qty_in_invoice
            if requested_qty > available_stock:
                messagebox.showwarning("Stock Warning", f"Only {available_stock} units in stock. Reduce quantity.")
                return
        for item in self.invoice_items:
            if item['id'] == prod_id:
                item['quantity'] += int(qty)
                item['disc_pct'] = disc_pct_val
                item['disc_amt'] = disc_amt_val
                break
        else:
            self.invoice_items.append({'id': prod_id, 'name': name, 'price': price, 'quantity': int(qty), 'disc_pct': disc_pct_val, 'disc_amt': disc_amt_val})
        self.refresh_items_tree()
        self.update_total()

    def remove_item(self):
        selected = self.items_tree.selection()
        if selected:
            values = self.items_tree.item(selected[0], "values")
            for i, item in enumerate(self.invoice_items):
                if item['name'] == values[0]:
                    del self.invoice_items[i]
                    break
            self.refresh_items_tree()
            self.update_total()

    def refresh_items_tree(self):
        for row in self.items_tree.get_children():
            self.items_tree.delete(row)
        for item in self.invoice_items:
            # Calculate per-item discount
            base_total = item['price'] * item['quantity']
            disc_pct_val = item.get('disc_pct', 0)
            disc_amt_val = item.get('disc_amt', 0)
            discount = (base_total * disc_pct_val / 100) + disc_amt_val
            total = base_total - discount
            self.items_tree.insert("", "end", values=(item['name'], f"{item['price']:.2f}", item['quantity'], f"{disc_pct_val:.2f}", f"{disc_amt_val:.2f}", f"{total:.2f}"))

    def update_total(self):
        subtotal = 0
        for item in self.invoice_items:
            base_total = item['price'] * item['quantity']
            disc_pct_val = item.get('disc_pct', 0)
            disc_amt_val = item.get('disc_amt', 0)
            discount = (base_total * disc_pct_val / 100) + disc_amt_val
            subtotal += base_total - discount
        try:
            tax = float(self.tax_var.get())
        except ValueError:
            tax = 0
        try:
            bill_discount = float(self.discount_var.get())
        except ValueError:
            bill_discount = 0
        total = subtotal + (subtotal * tax / 100) - bill_discount
        self.total_var.set(f"{total:.2f}")

    def on_customer_select(self, event):
        label = self.customer_var.get()
        self.selected_customer_id = self.customer_map.get(label)

    def preview_invoice(self):
        self.update_total()
        subtotal = sum(item['price'] * item['quantity'] for item in self.invoice_items)
        tax = float(self.tax_var.get() or 0)
        discount = float(self.discount_var.get() or 0)
        total = float(self.total_var.get() or 0)
        preview = f"Subtotal: ₹{subtotal:.2f}\nGST: {tax:.2f}%\nDiscount: ₹{discount:.2f}\nTotal: ₹{total:.2f}"
        messagebox.showinfo("Invoice Preview", preview)

    def save_invoice(self):
        if not self.selected_customer_id:
            messagebox.showerror("Validation Error", "Select a customer.")
            return
        if not self.invoice_items:
            messagebox.showerror("Validation Error", "Add at least one product.")
            return
        try:
            tax = float(self.tax_var.get())
        except ValueError:
            tax = 0
        try:
            bill_discount = float(self.discount_var.get())
        except ValueError:
            bill_discount = 0
        subtotal = sum(item['price'] * item['quantity'] for item in self.invoice_items)
        total = subtotal + (subtotal * tax / 100) - bill_discount
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        invoice_id = db_invoices.add_invoice(self.selected_customer_id, date_str, subtotal, subtotal * tax / 100, bill_discount)
        if not invoice_id:
            messagebox.showerror("Error", "Failed to save invoice.")
            return
        for item in self.invoice_items:
            # Decrease stock for each product
            success = db_products.decrease_stock(item['id'], item['quantity'])
            if not success:
                messagebox.showerror("Stock Error", f"Failed to update stock for {item['name']}. Invoice not saved.")
                return
            db_invoices.add_invoice_item(invoice_id, item['id'], item['quantity'], item['price'])
        # Live update product lists in both tabs
        self.load_products()
        if self.app and hasattr(self.app, 'products_tab'):
            self.app.products_tab.load_products()
        self.load_invoices()
        self.export_invoice_pdf(invoice_id)
        self.invoice_items.clear()
        self.refresh_items_tree()
        self.update_total()
        messagebox.showinfo("Success", f"Invoice #{invoice_id} saved and exported to PDF.")

    def load_invoices(self):
        if hasattr(self, 'invoice_tree'):
            for row in self.invoice_tree.get_children():
                self.invoice_tree.delete(row)
            invoices = db_invoices.get_all_invoices()
            for inv in invoices:
                cust = db_customers.get_customer_by_id(inv[1])
                cust_name = cust[1] if cust else "Unknown"
                self.invoice_tree.insert("", "end", values=(inv[0], cust_name, inv[2], f"{inv[3]:.2f}"))

    def export_invoice_pdf(self, invoice_id):
        invoice = db_invoices.get_invoice_by_id(invoice_id)
        if not invoice:
            return
        customer = db_customers.get_customer_by_id(invoice[1]) if invoice else None
        items = db_invoices.get_invoice_items(invoice_id) if invoice else []
        item_list = []
        for item in items:
            prod = db_products.get_product_by_id(item[2])
            item_list.append({
                'name': prod[1] if prod else 'Unknown',
                'quantity': item[3],
                'price': item[4]
            })
        invoice_dict = {
            'id': invoice[0],
            'date': invoice[2],
            'total': invoice[3],
            'tax': invoice[4],
            'discount': invoice[5]
        }
        customer_dict = {
            'name': customer[1] if customer else '',
            'phone': customer[2] if customer else '',
            'email': customer[3] if customer else ''
        }
        export_invoice_to_pdf(invoice_dict, customer_dict, item_list)

    def export_selected_invoice(self):
        selected = self.invoice_tree.selection()
        if not selected:
            messagebox.showwarning("Select Invoice", "Select an invoice to export.")
            return
        invoice_id = int(self.invoice_tree.item(selected[0], "values")[0])
        self.export_invoice_pdf(invoice_id)
        messagebox.showinfo("Exported", f"Invoice #{invoice_id} exported to PDF.")

    def send_selected_invoice_whatsapp(self):
        selected = self.invoice_tree.selection()
        if not selected:
            messagebox.showwarning("No Invoice Selected", "Select an invoice to send.")
            return
        values = self.invoice_tree.item(selected[0], "values")
        invoice_id = values[0]
        invoice = db_invoices.get_invoice_by_id(invoice_id)
        if not invoice:
            messagebox.showerror("Error", "Invoice not found.")
            return
        customer = db_customers.get_customer_by_id(invoice[1]) if invoice else None
        if not customer or not customer[2]:
            messagebox.showerror("Error", "Customer does not have a phone number.")
            return
        phone = customer[2]
        # Format phone for WhatsApp (country code required, e.g., +91 for India)
        if not phone.startswith('+'):
            phone = '+91' + phone  # Default to India; adjust as needed
        pdf_path = os.path.abspath(f"invoices/invoice_{invoice_id}.pdf")
        if not os.path.exists(pdf_path):
            self.export_invoice_pdf(invoice_id)
        # Selenium automation
        try:
            messagebox.showinfo("WhatsApp", "WhatsApp Web will open. Please scan QR if not already logged in.")
            driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))
            driver.get(f"https://web.whatsapp.com/send?phone={phone}")
            time.sleep(15)  # Wait for QR scan/login and chat to load
            # Click the attachment (paperclip) icon
            attach_btn = driver.find_element(By.XPATH, '//div[@title="Attach"]')
            attach_btn.click()
            time.sleep(1)
            # Click the document (paper) icon
            doc_btn = driver.find_element(By.XPATH, '//input[@accept="*/*"]')
            doc_btn.send_keys(pdf_path)
            time.sleep(2)
            # Click the send button
            send_btn = driver.find_element(By.XPATH, '//span[@data-icon="send"]')
            send_btn.click()
            time.sleep(5)
            driver.quit()
            messagebox.showinfo("Success", f"Invoice PDF sent to WhatsApp: {phone}")
        except Exception as e:
            messagebox.showerror("WhatsApp Error", f"Failed to send invoice: {e}") 