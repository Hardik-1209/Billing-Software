import tkinter as tk
from ui.app import BillingApp
from db.init_db import initialize_database, migrate_add_barcode_column

if __name__ == "__main__":
    initialize_database()
    migrate_add_barcode_column()
    root = tk.Tk()
    app = BillingApp(root)
    root.mainloop() 