import tkinter as tk
from tkinter import ttk, messagebox
from db import products as db_products
from utils import validation
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageTk
import os

class ProductsTab:
    def __init__(self, parent):
        self.frame = ttk.Frame(parent)
        self.selected_product_id = None
        self.setup_ui()
        self.load_products()

    def setup_ui(self):
        # Product Form
        form_frame = ttk.LabelFrame(self.frame, text="Product Details")
        form_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(form_frame, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.name_var, width=30).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Price:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.price_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.price_var, width=15).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form_frame, text="Quantity:").grid(row=0, column=4, padx=5, pady=5, sticky="e")
        self.quantity_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.quantity_var, width=10).grid(row=0, column=5, padx=5, pady=5)

        # Buttons
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=0, column=6, padx=10)
        ttk.Button(btn_frame, text="Add", command=self.add_product).pack(side="top", fill="x", pady=2)
        ttk.Button(btn_frame, text="Edit", command=self.edit_product).pack(side="top", fill="x", pady=2)
        ttk.Button(btn_frame, text="Delete", command=self.delete_product).pack(side="top", fill="x", pady=2)
        ttk.Button(btn_frame, text="Clear", command=self.clear_form).pack(side="top", fill="x", pady=2)

        # Barcode display
        barcode_frame = ttk.LabelFrame(self.frame, text="Product Barcode")
        barcode_frame.pack(fill="x", padx=10, pady=5)
        self.barcode_img_label = ttk.Label(barcode_frame)
        self.barcode_img_label.pack(side="left", padx=10, pady=5)
        self.save_barcode_btn = ttk.Button(barcode_frame, text="Save Barcode", command=self.save_barcode)
        self.save_barcode_btn.pack(side="left", padx=10, pady=5)

        # Product List
        list_frame = ttk.LabelFrame(self.frame, text="Product List")
        list_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("id", "name", "price", "quantity")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("price", text="Price")
        self.tree.heading("quantity", text="Quantity")
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("name", width=200)
        self.tree.column("price", width=100, anchor="e")
        self.tree.column("quantity", width=100, anchor="e")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        # Low stock warning label
        self.low_stock_label = ttk.Label(list_frame, text="", foreground="red")
        self.low_stock_label.pack(fill="x", padx=5, pady=2)

    def load_products(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        low_stock_products = []
        for prod in db_products.get_all_products():
            self.tree.insert("", "end", values=prod, tags=("lowstock",) if prod[3] <= 5 else ())
            if prod[3] <= 5:
                low_stock_products.append(f"{prod[1]} (Qty: {prod[3]})")
        self.tree.tag_configure("lowstock", background="#ffe5e5")
        if low_stock_products:
            self.low_stock_label.config(text=f"Low stock: {', '.join(low_stock_products)}")
        else:
            self.low_stock_label.config(text="")
        self.show_selected_barcode()

    def add_product(self):
        name = self.name_var.get().strip()
        price = self.price_var.get().strip()
        quantity = self.quantity_var.get().strip()
        if not validation.not_empty(name):
            messagebox.showerror("Validation Error", "Product name is required.")
            return
        if not validation.valid_price(price):
            messagebox.showerror("Validation Error", "Enter a valid price.")
            return
        if not validation.valid_quantity(quantity):
            messagebox.showerror("Validation Error", "Enter a valid quantity.")
            return
        if db_products.add_product(name, float(price), int(quantity)):
            self.load_products()
            self.clear_form()
        else:
            messagebox.showerror("Error", "Failed to add product.")

    def edit_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Select Product", "Select a product to edit.")
            return
        name = self.name_var.get().strip()
        price = self.price_var.get().strip()
        quantity = self.quantity_var.get().strip()
        if not validation.not_empty(name):
            messagebox.showerror("Validation Error", "Product name is required.")
            return
        if not validation.valid_price(price):
            messagebox.showerror("Validation Error", "Enter a valid price.")
            return
        if not validation.valid_quantity(quantity):
            messagebox.showerror("Validation Error", "Enter a valid quantity.")
            return
        if db_products.edit_product(self.selected_product_id, name, float(price), int(quantity)):
            self.load_products()
            self.clear_form()
        else:
            messagebox.showerror("Error", "Failed to edit product.")

    def delete_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Select Product", "Select a product to delete.")
            return
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this product?"):
            if db_products.delete_product(self.selected_product_id):
                self.load_products()
                self.clear_form()
            else:
                messagebox.showerror("Error", "Failed to delete product.")

    def clear_form(self):
        self.selected_product_id = None
        self.name_var.set("")
        self.price_var.set("")
        self.quantity_var.set("")
        self.tree.selection_remove(self.tree.selection())

    def on_tree_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0], "values")
            self.selected_product_id = values[0]
            self.name_var.set(values[1])
            self.price_var.set(values[2])
            self.quantity_var.set(values[3])
            self.show_selected_barcode()

    def show_selected_barcode(self):
        if not self.selected_product_id:
            self.barcode_img_label.config(image="")
            return
        prod = db_products.get_product_by_id(self.selected_product_id)
        if not prod:
            self.barcode_img_label.config(image="")
            return
        barcode_val = prod[4] if len(prod) > 4 else None
        if not barcode_val:
            # Auto-generate barcode (EAN13, using product ID padded)
            barcode_val = str(prod[0]).zfill(12)
            db_products.set_product_barcode(prod[0], barcode_val)
        # Ensure barcode_val is 12 digits
        barcode_val = str(barcode_val).zfill(12)
        barcode_dir = os.path.join("assets", "barcodes")
        if not os.path.exists(barcode_dir):
            os.makedirs(barcode_dir)
        barcode_path_base = os.path.join(barcode_dir, f"barcode_{barcode_val}")
        barcode_path = barcode_path_base + ".png"
        try:
            ean = barcode.get('ean13', barcode_val, writer=ImageWriter())
            ean.save(barcode_path_base)
            img = Image.open(barcode_path)
            img = img.resize((180, 60))
            self._barcode_img = ImageTk.PhotoImage(img)
            self.barcode_img_label.config(image=self._barcode_img)
        except Exception as e:
            self.barcode_img_label.config(image="")
            import tkinter.messagebox as messagebox
            messagebox.showerror("Barcode Error", f"Failed to generate barcode: {e}")
        finally:
            if os.path.exists(barcode_path):
                os.remove(barcode_path)
        self.current_barcode_val = barcode_val

    def save_barcode(self):
        if not self.selected_product_id:
            messagebox.showwarning("No Product", "Select a product to save barcode.")
            return
        prod = db_products.get_product_by_id(self.selected_product_id)
        if not prod:
            messagebox.showwarning("No Product", "Select a product to save barcode.")
            return
        barcode_val = prod[4] if len(prod) > 4 else None
        if not barcode_val:
            barcode_val = str(prod[0]).zfill(12)
        barcode_val = str(barcode_val).zfill(12)
        barcode_dir = os.path.join("assets", "barcodes")
        if not os.path.exists(barcode_dir):
            os.makedirs(barcode_dir)
        try:
            ean = barcode.get('ean13', barcode_val, writer=ImageWriter())
            save_path_base = os.path.join(barcode_dir, f"barcode_{barcode_val}")
            save_path = save_path_base + ".png"
            ean.save(save_path_base)
            messagebox.showinfo("Barcode Saved", f"Barcode saved as {save_path}.")
        except Exception as e:
            messagebox.showerror("Barcode Error", f"Failed to save barcode: {e}") 