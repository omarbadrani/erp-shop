import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


def open_suppliers(parent_frame):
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
    search_entry = tk.Entry(search_frame, width=30)
    search_entry.pack(side="left", padx=5)

    def search_suppliers():
        search_term = search_entry.get()

        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM suppliers WHERE name LIKE ?", (f"%{search_term}%",))
        suppliers = cursor.fetchall()
        conn.close()

        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Add search results
        for supplier in suppliers:
            tree.insert("", "end", values=supplier)

    tk.Button(search_frame, text="Search", command=search_suppliers).pack(side="left", padx=5)

    # Treeview frame
    tree_frame = tk.Frame(main_frame)
    tree_frame.pack(fill="both", expand=True, pady=10)

    # Treeview
    tree = ttk.Treeview(tree_frame, columns=("ID", "Name", "Phone", "Address"), show="headings")

    tree.heading("ID", text="ID")
    tree.heading("Name", text="Name")
    tree.heading("Phone", text="Phone")
    tree.heading("Address", text="Address")

    tree.column("ID", width=50)
    tree.column("Name", width=150)
    tree.column("Phone", width=100)
    tree.column("Address", width=200)

    tree.pack(side="left", fill="both", expand=True)

    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # Button frame
    button_frame = tk.Frame(main_frame)
    button_frame.pack(fill="x", pady=10)

    def add_supplier():
        add_window = tk.Toplevel(parent_frame)
        add_window.title("Add Supplier")

        # Form fields
        tk.Label(add_window, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        name_entry = tk.Entry(add_window, width=30)
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Phone:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        phone_entry = tk.Entry(add_window, width=30)
        phone_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Address:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        address_entry = tk.Entry(add_window, width=30)
        address_entry.grid(row=2, column=1, padx=5, pady=5)

        def save_supplier():
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()

                cursor.execute('''
                INSERT INTO suppliers (name, phone, address)
                VALUES (?, ?, ?)
                ''', (
                    name_entry.get(),
                    phone_entry.get(),
                    address_entry.get()
                ))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Supplier added successfully")
                add_window.destroy()
                refresh_suppliers()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add supplier: {str(e)}")

        tk.Button(add_window, text="Save", command=save_supplier).grid(row=3, column=1, pady=10, sticky="e")

    def edit_supplier():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a supplier to edit")
            return

        supplier_id = tree.item(selected_item[0])['values'][0]

        edit_window = tk.Toplevel(parent_frame)
        edit_window.title("Edit Supplier")

        # Get supplier details
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM suppliers WHERE id=?", (supplier_id,))
        supplier = cursor.fetchone()
        conn.close()

        if not supplier:
            messagebox.showerror("Error", "Supplier not found")
            return

        # Form fields
        tk.Label(edit_window, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        name_entry = tk.Entry(edit_window, width=30)
        name_entry.insert(0, supplier[1])
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Phone:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        phone_entry = tk.Entry(edit_window, width=30)
        phone_entry.insert(0, supplier[2])
        phone_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Address:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        address_entry = tk.Entry(edit_window, width=30)
        address_entry.insert(0, supplier[3])
        address_entry.grid(row=2, column=1, padx=5, pady=5)

        def update_supplier():
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()

                cursor.execute('''
                UPDATE suppliers SET 
                    name=?, 
                    phone=?, 
                    address=?
                WHERE id=?
                ''', (
                    name_entry.get(),
                    phone_entry.get(),
                    address_entry.get(),
                    supplier_id
                ))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Supplier updated successfully")
                edit_window.destroy()
                refresh_suppliers()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update supplier: {str(e)}")

        tk.Button(edit_window, text="Update", command=update_supplier).grid(row=3, column=1, pady=10, sticky="e")

    def delete_supplier():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a supplier to delete")
            return

        supplier_id = tree.item(selected_item[0])['values'][0]

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this supplier?"):
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM suppliers WHERE id=?", (supplier_id,))
                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Supplier deleted successfully")
                refresh_suppliers()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete supplier: {str(e)}")

    def refresh_suppliers():
        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Fetch all suppliers
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM suppliers")
        suppliers = cursor.fetchall()
        conn.close()

        # Add suppliers to treeview
        for supplier in suppliers:
            tree.insert("", "end", values=supplier)

    # Add buttons
    tk.Button(button_frame, text="Add Supplier", command=add_supplier).pack(side="left", padx=5)
    tk.Button(button_frame, text="Edit Supplier", command=edit_supplier).pack(side="left", padx=5)
    tk.Button(button_frame, text="Delete Supplier", command=delete_supplier).pack(side="left", padx=5)
    tk.Button(button_frame, text="Refresh", command=refresh_suppliers).pack(side="right", padx=5)

    # Load initial data
    refresh_suppliers()