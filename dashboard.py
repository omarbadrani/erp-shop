import tkinter as tk
from tkinter import ttk
import stock
import sales
import purchases
import clients
import suppliers
import finance
import hr
import maintenance
import reports
import settings


def open_dashboard(role):
    root = tk.Tk()
    root.title("ERP System - Dashboard")
    root.geometry("800x600")

    # Center the window
    window_width = 800
    window_height = 600
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")

    # Create menu frame
    menu_frame = tk.Frame(root, bg="#f0f0f0", width=200)
    menu_frame.pack(side="left", fill="y")

    # Main content frame
    content_frame = tk.Frame(root)
    content_frame.pack(side="right", expand=True, fill="both")

    # Welcome label
    welcome_label = tk.Label(menu_frame, text=f"Welcome\nRole: {role.capitalize()}",
                             font=("Arial", 12), bg="#f0f0f0")
    welcome_label.pack(pady=20)

    # Create buttons based on role
    buttons = []

    if role == "admin":
        buttons = [
            ("Stock Management", lambda: stock.open_stock(content_frame)),
            ("Sales", lambda: sales.open_sales(content_frame)),
            ("Purchases", lambda: purchases.open_purchases(content_frame)),
            ("Clients", lambda: clients.open_clients(content_frame)),
            ("Suppliers", lambda: suppliers.open_suppliers(content_frame)),
            ("Finance", lambda: finance.open_finance(content_frame)),
            ("HR", lambda: hr.open_hr(content_frame)),
            ("Maintenance", lambda: maintenance.open_maintenance(content_frame)),
            ("Reports", lambda: reports.open_reports(content_frame)),
            ("Settings", lambda: settings.open_settings(content_frame))
        ]
    elif role == "manager":
        buttons = [
            ("Stock Management", lambda: stock.open_stock(content_frame)),
            ("Sales", lambda: sales.open_sales(content_frame)),
            ("Purchases", lambda: purchases.open_purchases(content_frame)),
            ("Reports", lambda: reports.open_reports(content_frame))
        ]
    elif role == "employee":
        buttons = [
            ("Sales", lambda: sales.open_sales(content_frame))
        ]

    # Add buttons to menu
    for text, command in buttons:
        btn = tk.Button(menu_frame, text=text, width=20, command=command)
        btn.pack(pady=5, padx=10, anchor="w")

    # Exit button
    tk.Button(menu_frame, text="Logout", width=20,
              command=lambda: logout(root)).pack(pady=20, padx=10, anchor="w")

    # Default content
    default_label = tk.Label(content_frame, text="Select a module from the menu",
                             font=("Arial", 14))
    default_label.pack(expand=True)

    root.mainloop()


def logout(root):
    root.destroy()
    import login
    login.open_login()