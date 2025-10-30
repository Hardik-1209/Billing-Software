import tkinter as tk
from tkinter import ttk
from db import invoices as db_invoices, customers as db_customers
from datetime import datetime

class ReportsTab:
    def __init__(self, parent):
        self.frame = ttk.Frame(parent)
        self.setup_ui()
        self.load_invoices()
        self.update_summary()

    def setup_ui(self):
        # Date Range Filter
        filter_frame = ttk.LabelFrame(self.frame, text="Sales Report")
        filter_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(filter_frame, text="From:").grid(row=0, column=0, padx=5, pady=5)
        self.from_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.from_var, width=12).grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(filter_frame, text="To:").grid(row=0, column=2, padx=5, pady=5)
        self.to_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.to_var, width=12).grid(row=0, column=3, padx=5, pady=5)
        ttk.Button(filter_frame, text="Apply Filter", command=self.load_invoices).grid(row=0, column=4, padx=10)

        # Invoice List
        list_frame = ttk.LabelFrame(self.frame, text="Invoices")
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("id", "customer", "date", "total")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("id", text="ID")
        self.tree.heading("customer", text="Customer")
        self.tree.heading("date", text="Date")
        self.tree.heading("total", text="Total")
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("customer", width=200)
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("total", width=100, anchor="e")
        self.tree.pack(fill="both", expand=True)

        # Sales Summary
        summary_frame = ttk.LabelFrame(self.frame, text="Sales Summary")
        summary_frame.pack(fill="x", padx=10, pady=5)
        self.daily_var = tk.StringVar(value="0.00")
        self.monthly_var = tk.StringVar(value="0.00")
        ttk.Label(summary_frame, text="Today's Sales:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Label(summary_frame, textvariable=self.daily_var, width=12, relief="sunken").grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(summary_frame, text="This Month's Sales:").grid(row=0, column=2, padx=5, pady=5)
        ttk.Label(summary_frame, textvariable=self.monthly_var, width=12, relief="sunken").grid(row=0, column=3, padx=5, pady=5)

        # Stock Report Section
        stock_frame = ttk.LabelFrame(self.frame, text="Stock Report")
        stock_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("id", "name", "price", "quantity")
        self.stock_tree = ttk.Treeview(stock_frame, columns=columns, show="headings", selectmode="browse")
        self.stock_tree.heading("id", text="ID")
        self.stock_tree.heading("name", text="Name")
        self.stock_tree.heading("price", text="Price")
        self.stock_tree.heading("quantity", text="Quantity")
        self.stock_tree.column("id", width=50, anchor="center")
        self.stock_tree.column("name", width=200)
        self.stock_tree.column("price", width=100, anchor="e")
        self.stock_tree.column("quantity", width=100, anchor="e")
        self.stock_tree.pack(fill="both", expand=True)
        self.stock_tree.tag_configure("lowstock", background="#ffe5e5")
        self.load_stock_report()

    def load_stock_report(self):
        from db import products as db_products
        for row in self.stock_tree.get_children():
            self.stock_tree.delete(row)
        for prod in db_products.get_all_products():
            self.stock_tree.insert("", "end", values=prod, tags=("lowstock",) if prod[3] <= 5 else ())

    def load_invoices(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        from_date = self.from_var.get().strip()
        to_date = self.to_var.get().strip()
        invoices = db_invoices.get_all_invoices()
        for inv in invoices:
            date_str = inv[2][:10]  # YYYY-MM-DD
            if from_date and date_str < from_date:
                continue
            if to_date and date_str > to_date:
                continue
            cust = db_customers.get_customer_by_id(inv[1])
            cust_name = cust[1] if cust else "Unknown"
            self.tree.insert("", "end", values=(inv[0], cust_name, inv[2], f"{inv[3]:.2f}"))
        self.update_summary()
        # Live update stock report
        self.load_stock_report()

    def update_summary(self):
        today = datetime.now().strftime("%Y-%m-%d")
        month = datetime.now().strftime("%Y-%m")
        daily_total = 0
        monthly_total = 0
        invoices = db_invoices.get_all_invoices()
        for inv in invoices:
            date_str = inv[2][:10]
            if date_str == today:
                daily_total += inv[3]
            if date_str.startswith(month):
                monthly_total += inv[3]
        self.daily_var.set(f"₹{daily_total:.2f}")
        self.monthly_var.set(f"₹{monthly_total:.2f}") 