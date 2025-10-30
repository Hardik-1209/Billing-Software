import tkinter as tk
from tkinter import ttk, messagebox
from db import customers as db_customers
from utils import validation

class CustomersTab:
    def __init__(self, parent, app=None):
        self.app = app
        self.frame = ttk.Frame(parent)
        self.selected_customer_id = None
        self.setup_ui()
        self.load_customers()

    def setup_ui(self):
        # Customer Form
        form_frame = ttk.LabelFrame(self.frame, text="Customer Details")
        form_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(form_frame, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.name_var, width=30).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Phone:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.phone_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.phone_var, width=15).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form_frame, text="Email:").grid(row=0, column=4, padx=5, pady=5, sticky="e")
        self.email_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.email_var, width=25).grid(row=0, column=5, padx=5, pady=5)

        # Buttons
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=0, column=6, padx=10)
        ttk.Button(btn_frame, text="Add", command=self.add_customer).pack(side="top", fill="x", pady=2)
        ttk.Button(btn_frame, text="Edit", command=self.edit_customer).pack(side="top", fill="x", pady=2)
        ttk.Button(btn_frame, text="Delete", command=self.delete_customer).pack(side="top", fill="x", pady=2)
        ttk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="top", fill="x", pady=2)

        # Customer List
        list_frame = ttk.LabelFrame(self.frame, text="Customer List")
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("id", "name", "phone", "email")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("phone", text="Phone")
        self.tree.heading("email", text="Email")
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=200)
        self.tree.column("phone", width=120, anchor="center")
        self.tree.column("email", width=200)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def load_customers(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for cust in db_customers.get_all_customers():
            self.tree.insert("", "end", values=cust)

    def add_customer(self):
        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        if not validation.not_empty(name):
            messagebox.showerror("Validation Error", "Customer name is required.")
            return
        if not validation.valid_phone(phone):
            messagebox.showerror("Validation Error", "Enter a valid phone number (10-15 digits).")
            return
        if not validation.valid_email(email):
            messagebox.showerror("Validation Error", "Enter a valid email address.")
            return
        if db_customers.add_customer(name, phone, email):
            self.load_customers()
            self.clear_form()
            # Live update customer list in Invoices tab
            if self.app and hasattr(self.app, 'invoices_tab'):
                self.app.invoices_tab.load_customers()
        else:
            messagebox.showerror("Error", "Failed to add customer.")

    def edit_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Select Customer", "Select a customer to edit.")
            return
        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        if not validation.not_empty(name):
            messagebox.showerror("Validation Error", "Customer name is required.")
            return
        if not validation.valid_phone(phone):
            messagebox.showerror("Validation Error", "Enter a valid phone number (10-15 digits).")
            return
        if not validation.valid_email(email):
            messagebox.showerror("Validation Error", "Enter a valid email address.")
            return
        if db_customers.edit_customer(self.selected_customer_id, name, phone, email):
            self.load_customers()
            self.clear_form()
            # Live update customer list in Invoices tab
            if self.app and hasattr(self.app, 'invoices_tab'):
                self.app.invoices_tab.load_customers()
        else:
            messagebox.showerror("Error", "Failed to edit customer.")

    def delete_customer(self):
        if not self.selected_customer_id:
            messagebox.showwarning("Select Customer", "Select a customer to delete.")
            return
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this customer?"):
            if db_customers.delete_customer(self.selected_customer_id):
                self.load_customers()
                self.clear_form()
                # Live update customer list in Invoices tab
                if self.app and hasattr(self.app, 'invoices_tab'):
                    self.app.invoices_tab.load_customers()
            else:
                messagebox.showerror("Error", "Failed to delete customer.")

    def clear_form(self):
        self.selected_customer_id = None
        self.name_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        self.tree.selection_remove(self.tree.selection())

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0], "values")
            self.selected_customer_id = int(values[0])
            self.name_var.set(values[1])
            self.phone_var.set(values[2])
            self.email_var.set(values[3]) 