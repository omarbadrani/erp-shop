import tkinter as tk
from tkinter import messagebox
import sqlite3
import dashboard


class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ERP System - Login")
        self.root.geometry("400x300")

        # Center the window
        window_width = 400
        window_height = 300
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.create_widgets()

    def create_widgets(self):
        # Title
        tk.Label(self.root, text="ERP System Login", font=("Arial", 16)).pack(pady=20)

        # Username
        tk.Label(self.root, text="Username:").pack()
        self.username_entry = tk.Entry(self.root, width=30)
        self.username_entry.pack(pady=5)

        # Password
        tk.Label(self.root, text="Password:").pack()
        self.password_entry = tk.Entry(self.root, width=30, show="*")
        self.password_entry.pack(pady=5)

        # Login Button
        tk.Button(self.root, text="Login", command=self.login, width=15).pack(pady=20)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        conn = sqlite3.connect('erp.db')
        cursor = conn.cursor()

        cursor.execute("SELECT role FROM users WHERE username=? AND password=?", (username, password))
        result = cursor.fetchone()

        conn.close()

        if result:
            role = result[0]
            self.root.destroy()
            dashboard.open_dashboard(role)
        else:
            messagebox.showerror("Error", "Invalid username or password")


def open_login():
    root = tk.Tk()
    app = LoginApp(root)
    root.mainloop()


if __name__ == "__main__":
    open_login()