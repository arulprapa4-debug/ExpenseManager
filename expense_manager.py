import mysql.connector
import matplotlib.pyplot as plt
from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime

# ---------------- CONFIG & STYLING ----------------
COLORS = {
    "primary": "#2c3e50",    # Dark Slate
    "secondary": "#34495e",  # Lighter Slate
    "accent": "#3498db",     # Blue
    "success": "#27ae60",    # Green
    "danger": "#e74c3c",     # Red
    "bg": "#f4f7f6",         # Light Gray BG
    "text": "#ffffff"
}

class ExpenseTrackerPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker Pro v2.0")
        self.root.geometry("1000x700")
        self.root.config(bg=COLORS["bg"])

        # Database Connection
        try:
            self.db = mysql.connector.connect(
                host="localhost",
                user="root",
                password="arul2005",  # <-- UPDATE THIS TO YOUR MYSQL PASSWORD
                database="expense_db"
            )
            self.cursor = self.db.cursor()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Could not connect to MySQL: {err}")
            root.destroy()
            return

        # Variables
        self.amount_var = StringVar()
        self.category_var = StringVar(value="Food")
        self.desc_var = StringVar()
        self.date_var = StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.search_var = StringVar()

        self.setup_ui()
        self.view_expenses()

    def setup_ui(self):
        # --- Header ---
        header = Frame(self.root, bg=COLORS["primary"], height=80)
        header.pack(fill=X)
        Label(header, text="📊 EXPENSE TRACKER PRO", font=("Trebuchet MS", 22, "bold"), 
              fg="white", bg=COLORS["primary"]).pack(pady=20)

        # --- Dashboard Stats ---
        self.stat_frame = Frame(self.root, bg=COLORS["bg"])
        self.stat_frame.pack(pady=10, fill=X, padx=20)
        
        self.total_label = Label(self.stat_frame, text="Total Spent: $0.00", 
                                font=("Arial", 14, "bold"), bg=COLORS["bg"], fg=COLORS["primary"])
        self.total_label.pack(side=LEFT, padx=10)

        # --- Main Layout (Left: Form, Right: Table) ---
        main_content = Frame(self.root, bg=COLORS["bg"])
        main_content.pack(fill=BOTH, expand=True, padx=20, pady=10)

        # Form Frame
        form_frame = LabelFrame(main_content, text=" Add New Transaction ", 
                                font=("Arial", 10, "bold"), bg="white", padx=15, pady=15)
        form_frame.pack(side=LEFT, fill=Y, padx=(0, 20))

        fields = [
            ("Amount:", self.amount_var),
            ("Description:", self.desc_var),
            ("Date (YYYY-MM-DD):", self.date_var)
        ]

        for label, var in fields:
            Label(form_frame, text=label, bg="white", font=("Arial", 9)).pack(anchor=W, pady=(5, 0))
            Entry(form_frame, textvariable=var, font=("Arial", 10), bd=1, relief=SOLID).pack(fill=X, pady=5)

        Label(form_frame, text="Category:", bg="white", font=("Arial", 9)).pack(anchor=W, pady=(5, 0))
        ttk.Combobox(form_frame, textvariable=self.category_var, 
                     values=["Food", "Travel", "Shopping", "Bills", "Rent", "Health", "Other"]).pack(fill=X, pady=5)

        Button(form_frame, text="ADD EXPENSE", bg=COLORS["success"], fg="white", 
               font=("Arial", 10, "bold"), command=self.add_expense, cursor="hand2", bd=0, pady=10).pack(fill=X, pady=15)
        
        Button(form_frame, text="CLEAR FIELDS", bg=COLORS["secondary"], fg="white", 
               command=self.clear_fields, cursor="hand2", bd=0).pack(fill=X)

        # Table & Search Frame
        display_frame = Frame(main_content, bg="white")
        display_frame.pack(side=RIGHT, fill=BOTH, expand=True)

        # Search Bar
        search_bar = Frame(display_frame, bg="white")
        search_bar.pack(fill=X, pady=5, padx=5)
        Label(search_bar, text="Search:", bg="white").pack(side=LEFT, padx=5)
        Entry(search_bar, textvariable=self.search_var, font=("Arial", 10), width=30).pack(side=LEFT, padx=5)
        Button(search_bar, text="Search", command=self.search_data, bg=COLORS["accent"], fg="white").pack(side=LEFT, padx=2)
        Button(search_bar, text="Reset", command=self.view_expenses).pack(side=LEFT, padx=2)

        # Table Style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"), background="#dcdcdc")
        style.configure("Treeview", rowheight=30, font=("Arial", 10))
        style.map("Treeview", background=[('selected', COLORS["accent"])])

        self.tree = ttk.Treeview(display_frame, columns=("ID", "Amount", "Category", "Description", "Date"), show="headings")
        
        column_widths = {"ID": 50, "Amount": 100, "Category": 120, "Description": 200, "Date": 120}
        for col, width in column_widths.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor=CENTER if col != "Description" else W)
        
        self.tree.pack(fill=BOTH, expand=True)

        # Action Buttons
        action_frame = Frame(display_frame, bg="white")
        action_frame.pack(fill=X, pady=10)
        
        Button(action_frame, text="🗑 Delete Selected", bg=COLORS["danger"], fg="white", 
               font=("Arial", 9, "bold"), command=self.delete_expense, bd=0, padx=10, pady=5).pack(side=LEFT, padx=5)
        
        Button(action_frame, text="📅 Monthly Trend", command=self.monthly_report, padx=10).pack(side=RIGHT, padx=5)
        Button(action_frame, text="📊 Category Pie", command=self.show_report, padx=10).pack(side=RIGHT, padx=5)

    # ---------------- LOGIC ----------------

    def add_expense(self):
        try:
            amt = float(self.amount_var.get())
            cat = self.category_var.get()
            desc = self.desc_var.get()
            date = self.date_var.get()

            if not desc or not date:
                messagebox.showwarning("Input Error", "Please fill in all fields.")
                return

            # Quick date format validation
            datetime.strptime(date, '%Y-%m-%d')

            self.cursor.execute("INSERT INTO expenses (amount, category, description, date) VALUES (%s, %s, %s, %s)", 
                                (amt, cat, desc, date))
            self.db.commit()
            self.view_expenses()
            self.clear_fields()
            messagebox.showinfo("Success", "Transaction Recorded!")
        except ValueError:
            messagebox.showerror("Error", "Invalid Input. Ensure Amount is a number and Date is YYYY-MM-DD.")

    def view_expenses(self):
        self.tree.delete(*self.tree.get_children())
        self.cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
        rows = self.cursor.fetchall()
        
        total = 0
        for row in rows:
            self.tree.insert("", END, values=row)
            total += float(row[1])
        
        self.total_label.config(text=f"Total Spent: ${total:,.2f}")
        self.search_var.set("")

    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a row to delete.")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete the selected record(s)?"):
            for item in selected:
                item_id = self.tree.item(item)['values'][0]
                self.cursor.execute("DELETE FROM expenses WHERE id=%s", (item_id,))
            self.db.commit()
            self.view_expenses()

    def search_data(self):
        query = self.search_var.get()
        if not query:
            return
        
        val = f"%{query}%"
        self.tree.delete(*self.tree.get_children())
        self.cursor.execute("SELECT * FROM expenses WHERE category LIKE %s OR description LIKE %s OR date LIKE %s", 
                            (val, val, val))
        for row in self.cursor.fetchall():
            self.tree.insert("", END, values=row)

    def show_report(self):
        self.cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
        data = self.cursor.fetchall()
        if not data:
            messagebox.showinfo("No Data", "No expenses found to generate a report.")
            return
        
        plt.figure(figsize=(7, 7))
        plt.pie([float(row[1]) for row in data], labels=[row[0] for row in data], 
                autopct='%1.1f%%', startangle=140, colors=plt.cm.Pastel1.colors)
        plt.title("Expenses by Category")
        plt.tight_layout()
        plt.show()

    def monthly_report(self):
        self.cursor.execute("SELECT DATE_FORMAT(date, '%Y-%m') AS month, SUM(amount) FROM expenses GROUP BY month ORDER BY month")
        data = self.cursor.fetchall()
        if not data:
            messagebox.showinfo("No Data", "No expenses found.")
            return

        plt.figure(figsize=(9, 5))
        months = [row[0] for row in data]
        totals = [float(row[1]) for row in data]
        
        plt.plot(months, totals, marker='o', linestyle='-', color=COLORS["accent"], linewidth=2)
        plt.fill_between(months, totals, alpha=0.1, color=COLORS["accent"])
        plt.title("Spending Trend Over Time")
        plt.xlabel("Month")
        plt.ylabel("Total Expense ($)")
        plt.grid(axis='y', linestyle='--', alpha=0.5)
        plt.show()

    def clear_fields(self):
        self.amount_var.set("")
        self.desc_var.set("")
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        self.category_var.set("Food")

if __name__ == "__main__":
    root = Tk()
    app = ExpenseTrackerPro(root)
    root.mainloop()