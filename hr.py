import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import openpyxl
from tkinter import filedialog


def open_hr(parent_frame):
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

    def search_employees():
        search_term = search_entry.get()

        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees WHERE name LIKE ?", (f"%{search_term}%",))
        employees = cursor.fetchall()
        conn.close()

        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Add search results
        for employee in employees:
            tree.insert("", "end", values=employee)

    tk.Button(search_frame, text="Search", command=search_employees).pack(side="left", padx=5)

    # Treeview frame
    tree_frame = tk.Frame(main_frame)
    tree_frame.pack(fill="both", expand=True, pady=10)

    # Treeview
    tree = ttk.Treeview(tree_frame, columns=("ID", "Name", "Role", "Salary", "Phone"), show="headings")

    tree.heading("ID", text="ID")
    tree.heading("Name", text="Name")
    tree.heading("Role", text="Role")
    tree.heading("Salary", text="Salary")
    tree.heading("Phone", text="Phone")

    tree.column("ID", width=50)
    tree.column("Name", width=150)
    tree.column("Role", width=100)
    tree.column("Salary", width=100)
    tree.column("Phone", width=100)

    tree.pack(side="left", fill="both", expand=True)

    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # Button frame
    button_frame = tk.Frame(main_frame)
    button_frame.pack(fill="x", pady=10)

    def add_employee():
        add_window = tk.Toplevel(parent_frame)
        add_window.title("Add Employee")

        # Form fields
        tk.Label(add_window, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        name_entry = tk.Entry(add_window, width=30)
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Role:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        role_entry = tk.Entry(add_window, width=30)
        role_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Salary:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        salary_entry = tk.Entry(add_window, width=30)
        salary_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(add_window, text="Phone:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        phone_entry = tk.Entry(add_window, width=30)
        phone_entry.grid(row=3, column=1, padx=5, pady=5)

        def save_employee():
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()

                cursor.execute('''
                INSERT INTO employees (name, role, salary, phone)
                VALUES (?, ?, ?, ?)
                ''', (
                    name_entry.get(),
                    role_entry.get(),
                    float(salary_entry.get()),
                    phone_entry.get()
                ))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Employee added successfully")
                add_window.destroy()
                refresh_employees()
            except ValueError:
                messagebox.showerror("Error", "Invalid salary amount")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add employee: {str(e)}")

        tk.Button(add_window, text="Save", command=save_employee).grid(row=4, column=1, pady=10, sticky="e")

    def edit_employee():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an employee to edit")
            return

        employee_id = tree.item(selected_item[0])['values'][0]

        edit_window = tk.Toplevel(parent_frame)
        edit_window.title("Edit Employee")

        # Get employee details
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees WHERE id=?", (employee_id,))
        employee = cursor.fetchone()
        conn.close()

        if not employee:
            messagebox.showerror("Error", "Employee not found")
            return

        # Form fields
        tk.Label(edit_window, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        name_entry = tk.Entry(edit_window, width=30)
        name_entry.insert(0, employee[1])
        name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Role:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        role_entry = tk.Entry(edit_window, width=30)
        role_entry.insert(0, employee[2])
        role_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Salary:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        salary_entry = tk.Entry(edit_window, width=30)
        salary_entry.insert(0, employee[3])
        salary_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(edit_window, text="Phone:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        phone_entry = tk.Entry(edit_window, width=30)
        phone_entry.insert(0, employee[4])
        phone_entry.grid(row=3, column=1, padx=5, pady=5)

        def update_employee():
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()

                cursor.execute('''
                UPDATE employees SET 
                    name=?, 
                    role=?, 
                    salary=?, 
                    phone=?
                WHERE id=?
                ''', (
                    name_entry.get(),
                    role_entry.get(),
                    float(salary_entry.get()),
                    phone_entry.get(),
                    employee_id
                ))

                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Employee updated successfully")
                edit_window.destroy()
                refresh_employees()
            except ValueError:
                messagebox.showerror("Error", "Invalid salary amount")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update employee: {str(e)}")

        tk.Button(edit_window, text="Update", command=update_employee).grid(row=4, column=1, pady=10, sticky="e")

    def delete_employee():
        selected_item = tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select an employee to delete")
            return

        employee_id = tree.item(selected_item[0])['values'][0]

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this employee?"):
            try:
                conn = sqlite3.connect('erp.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM employees WHERE id=?", (employee_id,))
                conn.commit()
                conn.close()

                messagebox.showinfo("Success", "Employee deleted successfully")
                refresh_employees()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete employee: {str(e)}")

    def export_to_excel():
        # Get all employees
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees")
        employees = cursor.fetchall()
        conn.close()

        if not employees:
            messagebox.showwarning("Warning", "No employees to export")
            return

        # Ask for file location
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="Save as"
        )

        if not file_path:
            return

        # Create workbook and worksheet
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Employees"

        # Add headers
        sheet.append(["ID", "Name", "Role", "Salary", "Phone"])

        # Add data
        for employee in employees:
            sheet.append(employee)

        # Save the workbook
        try:
            workbook.save(file_path)
            messagebox.showinfo("Success", "Data exported successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export data: {str(e)}")

    def refresh_employees():
        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Fetch all employees
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees")
        employees = cursor.fetchall()
        conn.close()

        # Add employees to treeview
        for employee in employees:
            tree.insert("", "end", values=employee)

    # Add buttons
    tk.Button(button_frame, text="Add Employee", command=add_employee).pack(side="left", padx=5)
    tk.Button(button_frame, text="Edit Employee", command=edit_employee).pack(side="left", padx=5)
    tk.Button(button_frame, text="Delete Employee", command=delete_employee).pack(side="left", padx=5)
    tk.Button(button_frame, text="Export to Excel", command=export_to_excel).pack(side="left", padx=5)
    tk.Button(button_frame, text="Refresh", command=refresh_employees).pack(side="right", padx=5)

    # Load initial data
    refresh_employees()