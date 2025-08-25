import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


def open_clients(parent_frame):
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

    def search_clients():
        search_term = search_entry.get()

        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clients WHERE name LIKE ?", (f"%{search_term}%",))
        clients = cursor.fetchall()
        conn.close()

        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Add search results
        for client in clients:
            tree.insert("", "end", values=client)

    tk.Button(search_frame, text="Search", command=search_clients).pack(side="left", padx=5)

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

    def add_client():
        add_window = tk.Toplevel(parent_frame)
        add_window.title("Add Client")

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

        def save_client():
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()

                cursor.execute('''
                INSERT INTO clients (name, phone, address)
                VALUES (?, ?, ?)
                ''', (
                    name_entry.get(),
                    phone_entry.get(),
                    address_entry.get()
                ))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Client added successfully")
                add_window.destroy()
                refresh_clients()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add client: {str(e)}")

        tk.Button(add_window, text="Save", command=save_client).grid(row=3, column=1, pady=10, sticky="e")

    def edit_client():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a client to edit")
            return

        client_id = tree.item(selected_item[0])['values'][0]

        edit_window = tk.Toplevel(parent_frame)
        edit_window.title("Edit Client")

        # Get client details
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clients WHERE id=?", (client_id,))
        client = cursor.fetchone()
        conn.close()

        if not client:
            messagebox.showerror("Error", "Client not found")
            return

        # Form fields
        tk.Label(edit_window, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        name_entry = tk.Entry(edit_window, width=30)
        name_entry.insert(0, client[1])
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Phone:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        phone_entry = tk.Entry(edit_window, width=30)
        phone_entry.insert(0, client[2])
        phone_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Address:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        address_entry = tk.Entry(edit_window, width=30)
        address_entry.insert(0, client[3])
        address_entry.grid(row=2, column=1, padx=5, pady=5)

        def update_client():
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()

                cursor.execute('''
                UPDATE clients SET 
                    name=?, 
                    phone=?, 
                    address=?
                WHERE id=?
                ''', (
                    name_entry.get(),
                    phone_entry.get(),
                    address_entry.get(),
                    client_id
                ))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Client updated successfully")
                edit_window.destroy()
                refresh_clients()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update client: {str(e)}")

        tk.Button(edit_window, text="Update", command=update_client).grid(row=3, column=1, pady=10, sticky="e")

    def delete_client():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a client to delete")
            return

        client_id = tree.item(selected_item[0])['values'][0]

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this client?"):
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM clients WHERE id=?", (client_id,))
                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Client deleted successfully")
                refresh_clients()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete client: {str(e)}")

    def refresh_clients():
        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Fetch all clients
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clients")
        clients = cursor.fetchall()
        conn.close()

        # Add clients to treeview
        for client in clients:
            tree.insert("", "end", values=client)

    # Add buttons
    tk.Button(button_frame, text="Add Client", command=add_client).pack(side="left", padx=5)
    tk.Button(button_frame, text="Edit Client", command=edit_client).pack(side="left", padx=5)
    tk.Button(button_frame, text="Delete Client", command=delete_client).pack(side="left", padx=5)
    tk.Button(button_frame, text="Refresh", command=refresh_clients).pack(side="right", padx=5)

    # Load initial data
    refresh_clients()