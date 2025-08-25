import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


def open_maintenance(parent_frame):
    # Clear previous content
    for widget in parent_frame.winfo_children():
        widget.destroy()

    # Main frame
    main_frame = tk.Frame(parent_frame)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Add maintenance frame
    add_frame = tk.Frame(main_frame)
    add_frame.pack(fill="x", pady=5)

    tk.Label(add_frame, text="Description:").pack(side="left")
    description_entry = tk.Entry(add_frame, width=40)
    description_entry.pack(side="left", padx=5)

    status_var = tk.StringVar(value="pending")
    tk.Radiobutton(add_frame, text="Pending", variable=status_var, value="pending").pack(side="left", padx=5)
    tk.Radiobutton(add_frame, text="Completed", variable=status_var, value="completed").pack(side="left", padx=5)

    def add_maintenance():
        description = description_entry.get()
        status = status_var.get()

        if not description:
            messagebox.showwarning("Warning", "Please enter a description")
            return

        try:
            conn = sqlite3.connect('erp.db')
            cursor = conn.cursor()

            cursor.execute('''
            INSERT INTO maintenance (date, description, status)
            VALUES (?, ?, ?)
            ''', (
                datetime.now().strftime("%Y-%m-%d"),
                description,
                status
            ))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Maintenance task added successfully")
            description_entry.delete(0, "end")
            status_var.set("pending")
            refresh_maintenance()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add maintenance task: {str(e)}")

    tk.Button(add_frame, text="Add Task", command=add_maintenance).pack(side="left", padx=5)

    # Treeview frame
    tree_frame = tk.Frame(main_frame)
    tree_frame.pack(fill="both", expand=True, pady=10)

    tree = ttk.Treeview(tree_frame, columns=("ID", "Date", "Description", "Status"), show="headings")

    tree.heading("ID", text="ID")
    tree.heading("Date", text="Date")
    tree.heading("Description", text="Description")
    tree.heading("Status", text="Status")

    tree.column("ID", width=50)
    tree.column("Date", width=100)
    tree.column("Description", width=300)
    tree.column("Status", width=100)

    tree.pack(side="left", fill="both", expand=True)

    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # Button frame
    button_frame = tk.Frame(main_frame)
    button_frame.pack(fill="x", pady=10)

    def update_status():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a task to update")
            return

        task_id = tree.item(selected_item[0])['values'][0]
        current_status = tree.item(selected_item[0])['values'][3]

        new_status = "completed" if current_status == "pending" else "pending"

        try:
            conn = sqlite3.connect('erp.db')
            cursor = conn.cursor()

            cursor.execute('''
            UPDATE maintenance SET status=? WHERE id=?
            ''', (new_status, task_id))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Status updated successfully")
            refresh_maintenance()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update status: {str(e)}")

    def delete_task():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a task to delete")
            return

        task_id = tree.item(selected_item[0])['values'][0]

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this task?"):
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM maintenance WHERE id=?", (task_id,))
                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Task deleted successfully")
                refresh_maintenance()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete task: {str(e)}")

    def refresh_maintenance():
        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Fetch all maintenance tasks
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM maintenance ORDER BY date DESC")
        tasks = cursor.fetchall()
        conn.close()

        # Add tasks to treeview
        for task in tasks:
            tree.insert("", "end", values=task)

            # Highlight pending tasks
            if task[3] == "pending":
                tree.item(tree.get_children()[-1], tags=('pending',))

        # Configure tag for pending tasks
        tree.tag_configure('pending', background='#fff3cd')

    tk.Button(button_frame, text="Update Status", command=update_status).pack(side="left", padx=5)
    tk.Button(button_frame, text="Delete Task", command=delete_task).pack(side="left", padx=5)
    tk.Button(button_frame, text="Refresh", command=refresh_maintenance).pack(side="right", padx=5)

    # Load initial data
    refresh_maintenance()