import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


def open_stock(parent_frame):
    # Clear previous content
    for widget in parent_frame.winfo_children():
        widget.destroy()

    # Main frame
    main_frame = tk.Frame(parent_frame)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Search frame
    search_frame = tk.Frame(main_frame)
    search_frame.pack(fill="x", pady=5)

    tk.Label(search_frame, text="Search:").pack(side="left")
    search_entry = tk.Entry(search_frame, width=40)
    search_entry.pack(side="left", padx=5)

    search_by = ttk.Combobox(search_frame, values=["Name", "Barcode", "Category"], width=10)
    search_by.set("Name")
    search_by.pack(side="left", padx=5)

    def search_products():
        search_term = search_entry.get()
        search_type = search_by.get().lower()

        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()

        if search_type == "name":
            cursor.execute("SELECT * FROM products WHERE name LIKE ?", (f"%{search_term}%",))
        elif search_type == "barcode":
            cursor.execute("SELECT * FROM products WHERE barcode LIKE ?", (f"%{search_term}%",))
        elif search_type == "category":
            cursor.execute("SELECT * FROM products WHERE category LIKE ?", (f"%{search_term}%",))

        products = cursor.fetchall()
        conn.close()

        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Add search results
        for product in products:
            tree.insert("", "end", values=product)

    tk.Button(search_frame, text="Search", command=search_products).pack(side="left", padx=5)

    # Treeview frame
    tree_frame = tk.Frame(main_frame)
    tree_frame.pack(fill="both", expand=True, pady=10)

    # Treeview
    tree = ttk.Treeview(tree_frame, columns=("ID", "Name", "Barcode", "Category", "Buy Price", "Sell Price", "Quantity",
                                             "Supplier"), show="headings")

    tree.heading("ID", text="ID")
    tree.heading("Name", text="Name")
    tree.heading("Barcode", text="Barcode")
    tree.heading("Category", text="Category")
    tree.heading("Buy Price", text="Buy Price")
    tree.heading("Sell Price", text="Sell Price")
    tree.heading("Quantity", text="Quantity")
    tree.heading("Supplier", text="Supplier ID")

    tree.column("ID", width=50)
    tree.column("Name", width=150)
    tree.column("Barcode", width=100)
    tree.column("Category", width=100)
    tree.column("Buy Price", width=80)
    tree.column("Sell Price", width=80)
    tree.column("Quantity", width=80)
    tree.column("Supplier", width=80)

    tree.pack(side="left", fill="both", expand=True)

    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # Button frame
    button_frame = tk.Frame(main_frame)
    button_frame.pack(fill="x", pady=10)

    def add_product():
        add_window = tk.Toplevel(parent_frame)
        add_window.title("Add Product")

        # Form fields
        tk.Label(add_window, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        name_entry = tk.Entry(add_window, width=30)
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Barcode:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        barcode_entry = tk.Entry(add_window, width=30)
        barcode_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Category:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        category_entry = tk.Entry(add_window, width=30)
        category_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Buy Price:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        buy_price_entry = tk.Entry(add_window, width=30)
        buy_price_entry.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Sell Price:").grid(row=4, column=0, padx=5, pady=5, sticky="e")
        sell_price_entry = tk.Entry(add_window, width=30)
        sell_price_entry.grid(row=4, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Quantity:").grid(row=5, column=0, padx=5, pady=5, sticky="e")
        quantity_entry = tk.Entry(add_window, width=30)
        quantity_entry.grid(row=5, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Supplier ID:").grid(row=6, column=0, padx=5, pady=5, sticky="e")
        supplier_entry = tk.Entry(add_window, width=30)
        supplier_entry.grid(row=6, column=1, padx=5, pady=5)

        def save_product():
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()

                cursor.execute('''
                INSERT INTO products (name, barcode, category, buy_price, sell_price, quantity, supplier_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    name_entry.get(),
                    barcode_entry.get(),
                    category_entry.get(),
                    float(buy_price_entry.get()),
                    float(sell_price_entry.get()),
                    int(quantity_entry.get()),
                    int(supplier_entry.get()) if supplier_entry.get() else None
                ))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Product added successfully")
                add_window.destroy()
                refresh_products()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add product: {str(e)}")

        tk.Button(add_window, text="Save", command=save_product).grid(row=7, column=1, pady=10, sticky="e")

    def edit_product():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a product to edit")
            return

        product_id = tree.item(selected_item[0])['values'][0]

        edit_window = tk.Toplevel(parent_frame)
        edit_window.title("Edit Product")

        # Get product details
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id=?", (product_id,))
        product = cursor.fetchone()
        conn.close()

        if not product:
            messagebox.showerror("Error", "Product not found")
            return

        # Form fields
        tk.Label(edit_window, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        name_entry = tk.Entry(edit_window, width=30)
        name_entry.insert(0, product[1])
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Barcode:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        barcode_entry = tk.Entry(edit_window, width=30)
        barcode_entry.insert(0, product[2])
        barcode_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Category:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        category_entry = tk.Entry(edit_window, width=30)
        category_entry.insert(0, product[3])
        category_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Buy Price:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        buy_price_entry = tk.Entry(edit_window, width=30)
        buy_price_entry.insert(0, product[4])
        buy_price_entry.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Sell Price:").grid(row=4, column=0, padx=5, pady=5, sticky="e")
        sell_price_entry = tk.Entry(edit_window, width=30)
        sell_price_entry.insert(0, product[5])
        sell_price_entry.grid(row=4, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Quantity:").grid(row=5, column=0, padx=5, pady=5, sticky="e")
        quantity_entry = tk.Entry(edit_window, width=30)
        quantity_entry.insert(0, product[6])
        quantity_entry.grid(row=5, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Supplier ID:").grid(row=6, column=0, padx=5, pady=5, sticky="e")
        supplier_entry = tk.Entry(edit_window, width=30)
        supplier_entry.insert(0, product[7] if product[7] else "")
        supplier_entry.grid(row=6, column=1, padx=5, pady=5)

        def update_product():
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()

                cursor.execute('''
                UPDATE products SET 
                    name=?, 
                    barcode=?, 
                    category=?, 
                    buy_price=?, 
                    sell_price=?, 
                    quantity=?, 
                    supplier_id=?
                WHERE id=?
                ''', (
                    name_entry.get(),
                    barcode_entry.get(),
                    category_entry.get(),
                    float(buy_price_entry.get()),
                    float(sell_price_entry.get()),
                    int(quantity_entry.get()),
                    int(supplier_entry.get()) if supplier_entry.get() else None,
                    product_id
                ))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Product updated successfully")
                edit_window.destroy()
                refresh_products()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update product: {str(e)}")

        tk.Button(edit_window, text="Update", command=update_product).grid(row=7, column=1, pady=10, sticky="e")

    def delete_product():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a product to delete")
            return

        product_id = tree.item(selected_item[0])['values'][0]

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this product?"):
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Product deleted successfully")
                refresh_products()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete product: {str(e)}")

    def refresh_products():
        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Fetch all products
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products")
        products = cursor.fetchall()
        conn.close()

        # Add products to treeview
        for product in products:
            tree.insert("", "end", values=product)

            # Highlight low stock items
            if product[6] < 10:  # quantity
                tree.item(tree.get_children()[-1], tags=('low_stock',))

        # Configure tag for low stock
        tree.tag_configure('low_stock', background='#ffcccc')

    # Add buttons
    tk.Button(button_frame, text="Add Product", command=add_product).pack(side="left", padx=5)
    tk.Button(button_frame, text="Edit Product", command=edit_product).pack(side="left", padx=5)
    tk.Button(button_frame, text="Delete Product", command=delete_product).pack(side="left", padx=5)
    tk.Button(button_frame, text="Refresh", command=refresh_products).pack(side="right", padx=5)

    # Load initial data
    refresh_products()