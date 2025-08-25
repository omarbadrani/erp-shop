import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


def open_finance(parent_frame):
    # Clear previous content
    for widget in parent_frame.winfo_children():
        widget.destroy()

    # Main frame
    main_frame = tk.Frame(parent_frame)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Transaction type
    type_frame = tk.Frame(main_frame)
    type_frame.pack(fill="x", pady=5)

    tk.Label(type_frame, text="Transaction Type:").pack(side="left")
    transaction_type = tk.StringVar(value="income")
    tk.Radiobutton(type_frame, text="Income", variable=transaction_type, value="income").pack(side="left", padx=5)
    tk.Radiobutton(type_frame, text="Expense", variable=transaction_type, value="expense").pack(side="left", padx=5)

    # Date
    tk.Label(main_frame, text="Date:").pack(anchor="w")
    date_entry = tk.Entry(main_frame, width=20)
    date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
    date_entry.pack(fill="x", pady=5)

    # Amount
    tk.Label(main_frame, text="Amount:").pack(anchor="w")
    amount_entry = tk.Entry(main_frame, width=20)
    amount_entry.pack(fill="x", pady=5)

    # Description
    tk.Label(main_frame, text="Description:").pack(anchor="w")
    description_entry = tk.Text(main_frame, height=4, width=40)
    description_entry.pack(fill="x", pady=5)

    # Button frame
    button_frame = tk.Frame(main_frame)
    button_frame.pack(fill="x", pady=10)

    def add_transaction():
        try:
            trans_type = transaction_type.get()
            date = date_entry.get()
            amount = float(amount_entry.get())
            description = description_entry.get("1.0", "end-1c")

            if not date or amount <= 0:
                messagebox.showwarning("Warning", "Please enter valid date and amount")
                return

            conn = sqlite3.connect('erp.db')
            cursor = conn.cursor()

            cursor.execute('''
            INSERT INTO finance (date, type, amount, description)
            VALUES (?, ?, ?, ?)
            ''', (date, trans_type, amount, description))

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Transaction added successfully")

            # Clear form
            date_entry.delete(0, "end")
            date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
            amount_entry.delete(0, "end")
            description_entry.delete("1.0", "end")

            # Refresh transactions
            refresh_transactions()
        except ValueError:
            messagebox.showerror("Error", "Invalid amount")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add transaction: {str(e)}")

    tk.Button(button_frame, text="Add Transaction", command=add_transaction).pack(side="left", padx=5)

    # Transactions treeview
    tree_frame = tk.Frame(main_frame)
    tree_frame.pack(fill="both", expand=True, pady=10)

    tree = ttk.Treeview(tree_frame, columns=("ID", "Date", "Type", "Amount", "Description"), show="headings")

    tree.heading("ID", text="ID")
    tree.heading("Date", text="Date")
    tree.heading("Type", text="Type")
    tree.heading("Amount", text="Amount")
    tree.heading("Description", text="Description")

    tree.column("ID", width=50)
    tree.column("Date", width=100)
    tree.column("Type", width=80)
    tree.column("Amount", width=100)
    tree.column("Description", width=200)

    tree.pack(side="left", fill="both", expand=True)

    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # Summary frame
    summary_frame = tk.Frame(main_frame)
    summary_frame.pack(fill="x", pady=10)

    tk.Label(summary_frame, text="Income:").pack(side="left", padx=5)
    income_label = tk.Label(summary_frame, text="$0.00")
    income_label.pack(side="left", padx=5)

    tk.Label(summary_frame, text="Expenses:").pack(side="left", padx=5)
    expense_label = tk.Label(summary_frame, text="$0.00")
    expense_label.pack(side="left", padx=5)

    tk.Label(summary_frame, text="Balance:").pack(side="left", padx=5)
    balance_label = tk.Label(summary_frame, text="$0.00", font=("Arial", 10, "bold"))
    balance_label.pack(side="left", padx=5)

    def refresh_transactions():
        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Fetch all transactions
        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM finance ORDER BY date DESC")
        transactions = cursor.fetchall()

        # Calculate totals
        income = 0.0
        expense = 0.0

        for trans in transactions:
            tree.insert("", "end", values=trans)

            if trans[2] == "income":
                income += trans[3]
            else:
                expense += trans[3]

        balance = income - expense

        # Update labels
        income_label.config(text=f"${income:.2f}")
        expense_label.config(text=f"${expense:.2f}")
        balance_label.config(text=f"${balance:.2f}")

        # Color balance
        if balance >= 0:
            balance_label.config(fg="green")
        else:
            balance_label.config(fg="red")

        conn.close()

    # Load initial data
    refresh_transactions()