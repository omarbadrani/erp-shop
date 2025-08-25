import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import openpyxl
from tkinter import filedialog


def open_reports(parent_frame):
    # Clear previous content
    for widget in parent_frame.winfo_children():
        widget.destroy()

    # Main frame
    main_frame = tk.Frame(parent_frame)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Report type selection
    report_frame = tk.Frame(main_frame)
    report_frame.pack(fill="x", pady=5)

    tk.Label(report_frame, text="Report Type:").pack(side="left")
    report_type = ttk.Combobox(report_frame, values=[
        "Sales Report",
        "Inventory Report",
        "Financial Report",
        "Purchase Report"
    ], width=20)
    report_type.pack(side="left", padx=5)

    # Date range
    date_frame = tk.Frame(main_frame)
    date_frame.pack(fill="x", pady=5)

    tk.Label(date_frame, text="From:").pack(side="left")
    from_date = tk.Entry(date_frame, width=12)
    from_date.insert(0, (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"))
    from_date.pack(side="left", padx=5)

    tk.Label(date_frame, text="To:").pack(side="left")
    to_date = tk.Entry(date_frame, width=12)
    to_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
    to_date.pack(side="left", padx=5)

    # Button frame
    button_frame = tk.Frame(main_frame)
    button_frame.pack(fill="x", pady=10)

    # Results frame
    results_frame = tk.Frame(main_frame)
    results_frame.pack(fill="both", expand=True)

    # Treeview for tabular data
    tree = ttk.Treeview(results_frame)
    tree.pack(side="left", fill="both", expand=True)

    # Scrollbar
    scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # Matplotlib figure
    fig_frame = tk.Frame(main_frame)
    fig = None
    canvas = None

    def generate_report():
        nonlocal fig, canvas

        # Clear previous results
        for item in tree.get_children():
            tree.delete(item)

        if fig:
            fig.clf()
            plt.close(fig)
            canvas.get_tk_widget().destroy()
            fig_frame.pack_forget()

        report = report_type.get()
        start_date = from_date.get()
        end_date = to_date.get()

        if not report:
            messagebox.showwarning("Warning", "Please select a report type")
            return

        try:
            conn = sqlite3.connect('erp.db')
            cursor = conn.cursor()

            if report == "Sales Report":
                cursor.execute('''
                SELECT s.date, p.name, s.qty, s.total, c.name 
                FROM sales s
                JOIN products p ON s.product_id = p.id
                LEFT JOIN clients c ON s.client_id = c.id
                WHERE s.date BETWEEN ? AND ?
                ORDER BY s.date
                ''', (start_date, end_date))

                results = cursor.fetchall()

                # Configure treeview
                tree["columns"] = ("Date", "Product", "Qty", "Total", "Client")
                tree["show"] = "headings"

                for col in tree["columns"]:
                    tree.heading(col, text=col)
                    tree.column(col, width=100)

                # Add data
                for row in results:
                    tree.insert("", "end", values=row)

                # Generate chart
                cursor.execute('''
                SELECT date, SUM(total) 
                FROM sales 
                WHERE date BETWEEN ? AND ?
                GROUP BY date
                ORDER BY date
                ''', (start_date, end_date))

                chart_data = cursor.fetchall()

                if chart_data:
                    dates = [row[0] for row in chart_data]
                    totals = [row[1] for row in chart_data]

                    fig = plt.Figure(figsize=(8, 4), dpi=100)
                    ax = fig.add_subplot(111)
                    ax.plot(dates, totals, marker='o')
                    ax.set_title("Daily Sales")
                    ax.set_xlabel("Date")
                    ax.set_ylabel("Total Sales ($)")
                    ax.grid(True)

                    canvas = FigureCanvasTkAgg(fig, master=fig_frame)
                    canvas.draw()
                    canvas.get_tk_widget().pack(fill="both", expand=True)
                    fig_frame.pack(fill="both", expand=True)

            elif report == "Inventory Report":
                cursor.execute('''
                SELECT p.id, p.name, p.category, p.quantity, p.sell_price, s.name
                FROM products p
                LEFT JOIN suppliers s ON p.supplier_id = s.id
                ORDER BY p.quantity
                ''')

                results = cursor.fetchall()

                # Configure treeview
                tree["columns"] = ("ID", "Name", "Category", "Qty", "Price", "Supplier")
                tree["show"] = "headings"

                for col in tree["columns"]:
                    tree.heading(col, text=col)
                    tree.column(col, width=100)

                # Add data
                for row in results:
                    tree.insert("", "end", values=row)

                # Generate chart
                cursor.execute('''
                SELECT name, quantity 
                FROM products 
                ORDER BY quantity DESC
                LIMIT 10
                ''')

                chart_data = cursor.fetchall()

                if chart_data:
                    names = [row[0] for row in chart_data]
                    quantities = [row[1] for row in chart_data]

                    fig = plt.Figure(figsize=(8, 4), dpi=100)
                    ax = fig.add_subplot(111)
                    ax.bar(names, quantities)
                    ax.set_title("Top 10 Products by Quantity")
                    ax.set_xlabel("Product")
                    ax.set_ylabel("Quantity")
                    ax.grid(True)
                    plt.xticks(rotation=45)

                    canvas = FigureCanvasTkAgg(fig, master=fig_frame)
                    canvas.draw()
                    canvas.get_tk_widget().pack(fill="both", expand=True)
                    fig_frame.pack(fill="both", expand=True)

            elif report == "Financial Report":
                cursor.execute('''
                SELECT date, type, amount, description 
                FROM finance 
                WHERE date BETWEEN ? AND ?
                ORDER BY date
                ''', (start_date, end_date))

                results = cursor.fetchall()

                # Configure treeview
                tree["columns"] = ("Date", "Type", "Amount", "Description")
                tree["show"] = "headings"

                for col in tree["columns"]:
                    tree.heading(col, text=col)
                    tree.column(col, width=100)

                # Add data
                for row in results:
                    tree.insert("", "end", values=row)

                # Generate chart
                cursor.execute('''
                SELECT type, SUM(amount) 
                FROM finance 
                WHERE date BETWEEN ? AND ?
                GROUP BY type
                ''', (start_date, end_date))

                chart_data = cursor.fetchall()

                if chart_data:
                    types = [row[0] for row in chart_data]
                    amounts = [row[1] for row in chart_data]

                    fig = plt.Figure(figsize=(8, 4), dpi=100)
                    ax = fig.add_subplot(111)
                    ax.pie(amounts, labels=types, autopct='%1.1f%%')
                    ax.set_title("Income vs Expenses")

                    canvas = FigureCanvasTkAgg(fig, master=fig_frame)
                    canvas.draw()
                    canvas.get_tk_widget().pack(fill="both", expand=True)
                    fig_frame.pack(fill="both", expand=True)

            elif report == "Purchase Report":
                cursor.execute('''
                SELECT pu.date, p.name, pu.qty, pu.price, s.name
                FROM purchases pu
                JOIN products p ON pu.product_id = p.id
                JOIN suppliers s ON pu.supplier_id = s.id
                WHERE pu.date BETWEEN ? AND ?
                ORDER BY pu.date
                ''', (start_date, end_date))

                results = cursor.fetchall()

                # Configure treeview
                tree["columns"] = ("Date", "Product", "Qty", "Price", "Supplier")
                tree["show"] = "headings"

                for col in tree["columns"]:
                    tree.heading(col, text=col)
                    tree.column(col, width=100)

                # Add data
                for row in results:
                    tree.insert("", "end", values=row)

                # Generate chart
                cursor.execute('''
                SELECT s.name, SUM(pu.qty * pu.price)
                FROM purchases pu
                JOIN suppliers s ON pu.supplier_id = s.id
                WHERE pu.date BETWEEN ? AND ?
                GROUP BY s.name
                ORDER BY SUM(pu.qty * pu.price) DESC
                LIMIT 10
                ''', (start_date, end_date))

                chart_data = cursor.fetchall()

                if chart_data:
                    suppliers = [row[0] for row in chart_data]
                    totals = [row[1] for row in chart_data]

                    fig = plt.Figure(figsize=(8, 4), dpi=100)
                    ax = fig.add_subplot(111)
                    ax.bar(suppliers, totals)
                    ax.set_title("Purchases by Supplier")
                    ax.set_xlabel("Supplier")
                    ax.set_ylabel("Total Purchases ($)")
                    ax.grid(True)
                    plt.xticks(rotation=45)

                    canvas = FigureCanvasTkAgg(fig, master=fig_frame)
                    canvas.draw()
                    canvas.get_tk_widget().pack(fill="both", expand=True)
                    fig_frame.pack(fill="both", expand=True)

            conn.close()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")

    def export_report():
        # Get all items from treeview
        items = tree.get_children()
        if not items:
            messagebox.showwarning("Warning", "No data to export")
            return

        # Get column headers
        columns = tree["columns"]
        headers = [tree.heading(col)["text"] for col in columns]

        # Get all data
        data = []
        for item in items:
            data.append(tree.item(item)["values"])

        # Ask for file location
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            title="Save Report"
        )

        if not file_path:
            return

        # Create workbook and worksheet
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Report"

        # Add headers
        sheet.append(headers)

        # Add data
        for row in data:
            sheet.append(row)

        # Save the workbook
        try:
            workbook.save(file_path)
            messagebox.showinfo("Success", "Report exported successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export report: {str(e)}")

    tk.Button(button_frame, text="Generate Report", command=generate_report).pack(side="left", padx=5)
    tk.Button(button_frame, text="Export to Excel", command=export_report).pack(side="left", padx=5)