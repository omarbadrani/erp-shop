import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


def open_sales(parent_frame):
    # Clear previous content
    for widget in parent_frame.winfo_children():
        widget.destroy()

    # Main frame
    main_frame = tk.Frame(parent_frame)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Left frame (product selection)
    left_frame = tk.Frame(main_frame)
    left_frame.pack(side="left", fill="y", padx=5)

    # Right frame (cart)
    right_frame = tk.Frame(main_frame)
    right_frame.pack(side="right", fill="both", expand=True, padx=5)

    # Product selection
    tk.Label(left_frame, text="Add Product to Cart", font=("Arial", 12)).pack(pady=5)

    # Barcode entry
    tk.Label(left_frame, text="Barcode:").pack(anchor="w")
    barcode_entry = tk.Entry(left_frame, width=20)
    barcode_entry.pack(fill="x", pady=5)

    # Product details
    product_details_frame = tk.Frame(left_frame, bd=1, relief="solid", padx=5, pady=5)
    product_details_frame.pack(fill="x", pady=10)

    tk.Label(product_details_frame, text="Product:").grid(row=0, column=0, sticky="w")
    product_name_label = tk.Label(product_details_frame, text="")
    product_name_label.grid(row=0, column=1, sticky="w")

    tk.Label(product_details_frame, text="Price:").grid(row=1, column=0, sticky="w")
    product_price_label = tk.Label(product_details_frame, text="")
    product_price_label.grid(row=1, column=1, sticky="w")

    tk.Label(product_details_frame, text="Stock:").grid(row=2, column=0, sticky="w")
    product_stock_label = tk.Label(product_details_frame, text="")
    product_stock_label.grid(row=2, column=1, sticky="w")

    # Quantity
    tk.Label(left_frame, text="Quantity:").pack(anchor="w")
    quantity_spinbox = tk.Spinbox(left_frame, from_=1, to=100, width=5)
    quantity_spinbox.pack(anchor="w", pady=5)

    # Current product ID
    current_product_id = None

    def find_product():
        nonlocal current_product_id
        barcode = barcode_entry.get()

        if not barcode:
            messagebox.showwarning("Warning", "Please enter a barcode")
            return

        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, sell_price, quantity FROM products WHERE barcode=?", (barcode,))
        product = cursor.fetchone()
        conn.close()

        if product:
            current_product_id = product[0]
            product_name_label.config(text=product[1])
            product_price_label.config(text=f"${product[2]:.2f}")
            product_stock_label.config(text=product[3])

            # Update quantity spinbox max value
            quantity_spinbox.config(to=product[3])
        else:
            messagebox.showwarning("Warning", "Product not found")
            current_product_id = None
            product_name_label.config(text="")
            product_price_label.config(text="")
            product_stock_label.config(text="")

    tk.Button(left_frame, text="Find Product", command=find_product).pack(pady=5)

    # Cart treeview
    cart_tree = ttk.Treeview(right_frame, columns=("ID", "Name", "Price", "Qty", "Total"), show="headings")

    cart_tree.heading("ID", text="ID")
    cart_tree.heading("Name", text="Name")
    cart_tree.heading("Price", text="Price")
    cart_tree.heading("Qty", text="Qty")
    cart_tree.heading("Total", text="Total")

    cart_tree.column("ID", width=50)
    cart_tree.column("Name", width=150)
    cart_tree.column("Price", width=80)
    cart_tree.column("Qty", width=50)
    cart_tree.column("Total", width=80)

    cart_tree.pack(fill="both", expand=True, pady=5)

    # Scrollbar
    scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=cart_tree.yview)
    scrollbar.pack(side="right", fill="y")
    cart_tree.configure(yscrollcommand=scrollbar.set)

    # Total frame
    total_frame = tk.Frame(right_frame)
    total_frame.pack(fill="x", pady=10)

    tk.Label(total_frame, text="Total:", font=("Arial", 12)).pack(side="left")
    total_label = tk.Label(total_frame, text="$0.00", font=("Arial", 12, "bold"))
    total_label.pack(side="left", padx=10)

    # Client selection
    client_frame = tk.Frame(right_frame)
    client_frame.pack(fill="x", pady=5)

    tk.Label(client_frame, text="Client:").pack(side="left")
    client_var = tk.StringVar()
    client_combobox = ttk.Combobox(client_frame, textvariable=client_var, width=30)
    client_combobox.pack(side="left", padx=5)

    def load_clients():
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM clients")
        clients = cursor.fetchall()
        conn.close()

        client_combobox['values'] = [f"{client[0]} - {client[1]}" for client in clients]

    load_clients()

    # Button frame
    button_frame = tk.Frame(right_frame)
    button_frame.pack(fill="x", pady=10)

    def add_to_cart():
        nonlocal current_product_id
        if not current_product_id:
            messagebox.showwarning("Warning", "Please select a product first")
            return

        try:
            quantity = int(quantity_spinbox.get())
            if quantity <= 0:
                messagebox.showwarning("Warning", "Quantity must be positive")
                return

            # Get product details
            conn = sqlite3.connect('erp.db')
            cursor = conn.cursor()
            cursor.execute("SELECT name, sell_price FROM products WHERE id=?", (current_product_id,))
            product = cursor.fetchone()
            conn.close()

            if not product:
                messagebox.showerror("Error", "Product not found")
                return

            name, price = product
            total = price * quantity

            # Add to cart
            cart_tree.insert("", "end", values=(current_product_id, name, f"${price:.2f}", quantity, f"${total:.2f}"))

            # Update total
            update_total()

            # Clear product selection
            current_product_id = None
            barcode_entry.delete(0, "end")
            product_name_label.config(text="")
            product_price_label.config(text="")
            product_stock_label.config(text="")

        except ValueError:
            messagebox.showerror("Error", "Invalid quantity")

    def remove_from_cart():
        selected_item = cart_tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an item to remove")
            return

        cart_tree.delete(selected_item[0])
        update_total()

    def update_total():
        total = 0.0
        for item in cart_tree.get_children():
            values = cart_tree.item(item)['values']
            total += float(values[4][1:])  # Remove $ and convert to float

        total_label.config(text=f"${total:.2f}")

    def complete_sale():
        if not cart_tree.get_children():
            messagebox.showwarning("Warning", "Cart is empty")
            return

        # Get client ID
        client_text = client_var.get()
        client_id = None
        if client_text:
            client_id = int(client_text.split(" - ")[0])

        # Get current user ID (for demo, we'll use 1)
        user_id = 1

        try:
            conn = sqlite3.connect('erp.db')
            cursor = conn.cursor()

            # Get current date
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Process each item in cart
            for item in cart_tree.get_children():
                values = cart_tree.item(item)['values']
                product_id = values[0]
                quantity = values[3]
                total = float(values[4][1:])

                # Add to sales table
                cursor.execute('''
                INSERT INTO sales (date, product_id, qty, total, client_id, user_id)
                VALUES (?, ?, ?, ?, ?, ?)
                ''', (now, product_id, quantity, total, client_id, user_id))

                # Update product quantity
                cursor.execute("UPDATE products SET quantity = quantity - ? WHERE id=?", (quantity, product_id))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Sale completed successfully")

            # Clear cart
            for item in cart_tree.get_children():
                cart_tree.delete(item)

            total_label.config(text="$0.00")
            client_var.set("")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to complete sale: {str(e)}")

    tk.Button(button_frame, text="Add to Cart", command=add_to_cart).pack(side="left", padx=5)
    tk.Button(button_frame, text="Remove from Cart", command=remove_from_cart).pack(side="left", padx=5)
    tk.Button(button_frame, text="Complete Sale", command=complete_sale).pack(side="right", padx=5)