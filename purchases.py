import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


def open_purchases(parent_frame):
    # Clear previous content
    for widget in parent_frame.winfo_children():
        widget.destroy()

    # Main frame
    main_frame = tk.Frame(parent_frame)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Left frame (supplier and product selection)
    left_frame = tk.Frame(main_frame)
    left_frame.pack(side="left", fill="y", padx=5)

    # Right frame (purchase items)
    right_frame = tk.Frame(main_frame)
    right_frame.pack(side="right", fill="both", expand=True, padx=5)

    # Supplier selection
    tk.Label(left_frame, text="Supplier:", font=("Arial", 12)).pack(anchor="w", pady=5)

    supplier_var = tk.StringVar()
    supplier_combobox = ttk.Combobox(left_frame, textvariable=supplier_var, width=30)
    supplier_combobox.pack(fill="x", pady=5)

    def load_suppliers():
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM suppliers")
        suppliers = cursor.fetchall()
        conn.close()

        supplier_combobox['values'] = [f"{supplier[0]} - {supplier[1]}" for supplier in suppliers]

    load_suppliers()

    # Product selection
    tk.Label(left_frame, text="Product:", font=("Arial", 12)).pack(anchor="w", pady=5)

    product_var = tk.StringVar()
    product_combobox = ttk.Combobox(left_frame, textvariable=product_var, width=30)
    product_combobox.pack(fill="x", pady=5)

    def load_products():
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM products")
        products = cursor.fetchall()
        conn.close()

        product_combobox['values'] = [f"{product[0]} - {product[1]}" for product in products]

    load_products()

    # Product details frame
    product_details_frame = tk.Frame(left_frame, bd=1, relief="solid", padx=5, pady=5)
    product_details_frame.pack(fill="x", pady=10)

    tk.Label(product_details_frame, text="Current Price:").grid(row=0, column=0, sticky="w")
    current_price_label = tk.Label(product_details_frame, text="")
    current_price_label.grid(row=0, column=1, sticky="w")

    tk.Label(product_details_frame, text="Current Stock:").grid(row=1, column=0, sticky="w")
    current_stock_label = tk.Label(product_details_frame, text="")
    current_stock_label.grid(row=1, column=1, sticky="w")

    # Purchase details
    tk.Label(left_frame, text="Purchase Price:").pack(anchor="w")
    price_entry = tk.Entry(left_frame, width=15)
    price_entry.pack(fill="x", pady=5)

    tk.Label(left_frame, text="Quantity:").pack(anchor="w")
    quantity_spinbox = tk.Spinbox(left_frame, from_=1, to=1000, width=5)
    quantity_spinbox.pack(anchor="w", pady=5)

    # Current product ID
    current_product_id = None

    def on_product_select(event):
        nonlocal current_product_id
        product_text = product_var.get()
        if not product_text:
            return

        product_id = int(product_text.split(" - ")[0])
        current_product_id = product_id

        # Get product details
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT buy_price, quantity FROM products WHERE id=?", (product_id,))
        product = cursor.fetchone()
        conn.close()

        if product:
            current_price_label.config(text=f"${product[0]:.2f}")
            current_stock_label.config(text=product[1])
            price_entry.delete(0, "end")
            price_entry.insert(0, f"{product[0]:.2f}")

    product_combobox.bind("<<ComboboxSelected>>", on_product_select)

    # Purchase items treeview
    purchase_tree = ttk.Treeview(right_frame, columns=("ID", "Name", "Price", "Qty", "Total"), show="headings")

    purchase_tree.heading("ID", text="ID")
    purchase_tree.heading("Name", text="Name")
    purchase_tree.heading("Price", text="Price")
    purchase_tree.heading("Qty", text="Qty")
    purchase_tree.heading("Total", text="Total")

    purchase_tree.column("ID", width=50)
    purchase_tree.column("Name", width=150)
    purchase_tree.column("Price", width=80)
    purchase_tree.column("Qty", width=50)
    purchase_tree.column("Total", width=80)

    purchase_tree.pack(fill="both", expand=True, pady=5)

    # Scrollbar
    scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=purchase_tree.yview)
    scrollbar.pack(side="right", fill="y")
    purchase_tree.configure(yscrollcommand=scrollbar.set)

    # Total frame
    total_frame = tk.Frame(right_frame)
    total_frame.pack(fill="x", pady=10)

    tk.Label(total_frame, text="Total:", font=("Arial", 12)).pack(side="left")
    total_label = tk.Label(total_frame, text="$0.00", font=("Arial", 12, "bold"))
    total_label.pack(side="left", padx=10)

    # Button frame
    button_frame = tk.Frame(right_frame)
    button_frame.pack(fill="x", pady=10)

    def add_to_purchase():
        nonlocal current_product_id
        if not current_product_id:
            messagebox.showwarning("Warning", "Please select a product first")
            return

        supplier_text = supplier_var.get()
        if not supplier_text:
            messagebox.showwarning("Warning", "Please select a supplier")
            return

        try:
            price = float(price_entry.get())
            quantity = int(quantity_spinbox.get())

            if price <= 0 or quantity <= 0:
                messagebox.showwarning("Warning", "Price and quantity must be positive")
                return

            # Get product name
            conn = sqlite3.connect('erp.db')
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM products WHERE id=?", (current_product_id,))
            product_name = cursor.fetchone()[0]
            conn.close()

            total = price * quantity

            # Add to purchase tree
            purchase_tree.insert("", "end",
                                 values=(current_product_id, product_name, f"${price:.2f}", quantity, f"${total:.2f}"))

            # Update total
            update_total()

        except ValueError:
            messagebox.showerror("Error", "Invalid price or quantity")

    def remove_from_purchase():
        selected_item = purchase_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an item to remove")
            return

        purchase_tree.delete(selected_item[0])
        update_total()

    def update_total():
        total = 0.0
        for item in purchase_tree.get_children():
            values = purchase_tree.item(item)['values']
            total += float(values[4][1:])  # Remove $ and convert to float

        total_label.config(text=f"${total:.2f}")

    def complete_purchase():
        if not purchase_tree.get_children():
            messagebox.showwarning("Warning", "Purchase list is empty")
            return

        supplier_text = supplier_var.get()
        if not supplier_text:
            messagebox.showwarning("Warning", "Please select a supplier")
            return

        supplier_id = int(supplier_text.split(" - ")[0])

        # Get current user ID (for demo, we'll use 1)
        user_id = 1

        try:
            conn = sqlite3.connect('erp.db')
            cursor = conn.cursor()

            # Get current date
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Process each item in purchase
            for item in purchase_tree.get_children():
                values = purchase_tree.item(item)['values']
                product_id = values[0]
                price = float(values[2][1:])  # Remove $
                quantity = values[3]

                # Add to purchases table
                cursor.execute('''
                INSERT INTO purchases (date, product_id, qty, price, supplier_id, user_id)
                VALUES (?, ?, ?, ?, ?, ?)
                ''', (now, product_id, quantity, price, supplier_id, user_id))

                # Update product quantity and buy price
                cursor.execute('''
                UPDATE products 
                SET quantity = quantity + ?, buy_price = ?
                WHERE id=?
                ''', (quantity, price, product_id))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Purchase completed successfully")

            # Clear purchase
            for item in purchase_tree.get_children():
                purchase_tree.delete(item)

            total_label.config(text="$0.00")
            supplier_var.set("")
            product_var.set("")
            current_price_label.config(text="")
            current_stock_label.config(text="")
            price_entry.delete(0, "end")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to complete purchase: {str(e)}")

    tk.Button(button_frame, text="Add to Purchase", command=add_to_purchase).pack(side="left", padx=5)
    tk.Button(button_frame, text="Remove from Purchase", command=remove_from_purchase).pack(side="left", padx=5)
    tk.Button(button_frame, text="Complete Purchase", command=complete_purchase).pack(side="right", padx=5)