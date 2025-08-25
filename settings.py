import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os


def open_settings(parent_frame):
    # Clear previous content
    for widget in parent_frame.winfo_children():
        widget.destroy()

    # Main frame
    main_frame = tk.Frame(parent_frame)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Load current settings
    settings = {}
    if os.path.exists("config.json"):
        with open("config.json", "r") as f:
            settings = json.load(f)

    # Company name
    tk.Label(main_frame, text="Company Name:").pack(anchor="w")
    company_name = tk.StringVar(value=settings.get("company_name", ""))
    company_entry = tk.Entry(main_frame, textvariable=company_name, width=40)
    company_entry.pack(fill="x", pady=5)

    # Logo path
    tk.Label(main_frame, text="Logo Path:").pack(anchor="w")
    logo_path = tk.StringVar(value=settings.get("logo_path", ""))
    logo_entry = tk.Entry(main_frame, textvariable=logo_path, width=40)
    logo_entry.pack(fill="x", pady=5)

    def browse_logo():
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg"), ("All files", "*.*")]
        )
        if file_path:
            logo_path.set(file_path)

    tk.Button(main_frame, text="Browse...", command=browse_logo).pack(anchor="e", pady=5)

    # Save button
    def save_settings():
        settings = {
            "company_name": company_name.get(),
            "logo_path": logo_path.get()
        }

        try:
            with open("config.json", "w") as f:
                json.dump(settings, f)

            messagebox.showinfo("Success", "Settings saved successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save settings: {str(e)}")

    tk.Button(main_frame, text="Save Settings", command=save_settings).pack(pady=20)