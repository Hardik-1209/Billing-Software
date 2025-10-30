import tkinter as tk
from tkinter import ttk
from ui.products_tab import ProductsTab
from ui.customers_tab import CustomersTab
from ui.invoices_tab import InvoicesTab
from ui.reports_tab import ReportsTab

class BillingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Billing Software")
        self.root.geometry("900x600")
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True)

        self.products_tab = ProductsTab(self.notebook)
        self.customers_tab = CustomersTab(self.notebook, app=self)
        self.invoices_tab = InvoicesTab(self.notebook, app=self)
        self.reports_tab = ReportsTab(self.notebook)

        self.notebook.add(self.products_tab.frame, text="Products")
        self.notebook.add(self.customers_tab.frame, text="Customers")
        self.notebook.add(self.invoices_tab.frame, text="Invoices")
        self.notebook.add(self.reports_tab.frame, text="Reports") 