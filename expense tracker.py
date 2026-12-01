
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

# -------- DATABASE --------

db = sqlite3.connect("expenses.db")
cur = db.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    expense_date TEXT,
    category TEXT,
    description TEXT,
    amount REAL)""")
db.commit()


# -------- MAIN APPLICATION --------

class ExpenseTracker:

    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("950x650")
        self.root.configure(bg="#eef2f7")

        self.createui()
        self.loadexpenses()

    # -------- INTERFACE --------

    def createui(self):

        tk.Label(
            self.root,
            text="PERSONAL EXPENSE TRACKER",
            font=("Arial", 22, "bold"),
            bg="#17365d",
            fg="white",
            pady=18
        ).pack(fill="x")

        # Input form
        form = tk.LabelFrame(
            self.root,
            text="Add New Expense",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=15
        )
        form.pack(fill="x", padx=15, pady=15)

        tk.Label(form, text="Date (YYYY-MM-DD)",
                 bg="white").grid(row=0, column=0, padx=5, pady=8)

        self.dateentry = tk.Entry(form, width=18)
        self.dateentry.grid(row=0, column=1, padx=5)
        self.dateentry.insert(0, date.today().isoformat())

        tk.Label(form, text="Category",
                 bg="white").grid(row=0, column=2, padx=5)

        self.category = ttk.Combobox(
            form,
            values=[
                "Food", "Travel", "Shopping",
                "Education", "Bills", "Health",
                "Entertainment", "Other"
            ],
            state="readonly",
            width=16
        )
        self.category.grid(row=0, column=3, padx=5)
        self.category.set("Food")

        tk.Label(form, text="Description",
                 bg="white").grid(row=1, column=0, padx=5, pady=8)

        self.description = tk.Entry(form, width=18)
        self.description.grid(row=1, column=1, padx=5)

        tk.Label(form, text="Amount (₹)",
                 bg="white").grid(row=1, column=2, padx=5)

        self.amount = tk.Entry(form, width=18)
        self.amount.grid(row=1, column=3, padx=5)

        tk.Button(
            form,
            text="Add Expense",
            command=self.addexpense,
            bg="#198754",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15
        ).grid(row=2, column=0, columnspan=4, pady=12)

        # Search area
        searchframe = tk.Frame(self.root, bg="#eef2f7")
        searchframe.pack(fill="x", padx=15)

        tk.Label(
            searchframe,
            text="Search:",
            bg="#eef2f7",
            font=("Arial", 11, "bold")
        ).pack(side="left")

        self.search = tk.Entry(searchframe, width=30)
        self.search.pack(side="left", padx=8)

        tk.Button(
            searchframe,
            text="Search",
            command=self.searchexpenses,
            bg="#17365d",
            fg="white"
        ).pack(side="left", padx=5)

        tk.Button(
            searchframe,
            text="Show All",
            command=self.loadexpenses,
            bg="#6c757d",
            fg="white"
        ).pack(side="left", padx=5)

        # Expense table
        tableframe = tk.Frame(self.root, bg="white")
        tableframe.pack(fill="both", expand=True, padx=15, pady=12)

        columns = (
            "ID", "Date", "Category",
            "Description", "Amount"
        )

        self.table = ttk.Treeview(
            tableframe,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, anchor="center", width=130)

        self.table.column("Description", width=230)

        scrollbar = ttk.Scrollbar(
            tableframe,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Buttons
        buttonframe = tk.Frame(self.root, bg="#eef2f7")
        buttonframe.pack(fill="x", padx=15, pady=5)

        tk.Button(
            buttonframe,
            text="Delete Selected",
            command=self.deleteexpense,
            bg="#dc3545",
            fg="white",
            padx=12
        ).pack(side="left", padx=5)

        tk.Button(
            buttonframe,
            text="Category Summary",
            command=self.categorysummary,
            bg="#7952b3",
            fg="white",
            padx=12
        ).pack(side="left", padx=5)

        # Total display
        self.totallabel = tk.Label(
            self.root,
            text="Total Expenses: ₹0.00",
            font=("Arial", 17, "bold"),
            bg="#17365d",
            fg="white",
            pady=12
        )
        self.totallabel.pack(fill="x", side="bottom")

    # -------- ADD EXPENSE --------

    def addexpense(self):

        try:
            expensedate = self.dateentry.get().strip()
            category = self.category.get()
            description = self.description.get().strip()
            amount = float(self.amount.get())

            # Validate date
            date.fromisoformat(expensedate)

            if not category or not description:
                raise ValueError("Fill in all fields.")

            if amount <= 0:
                raise ValueError("Amount must be greater than zero.")

            cur.execute("""
                INSERT INTO expenses
                (expense_date, category, description, amount)
                VALUES (?, ?, ?, ?)
            """, (
                expensedate,
                category,
                description,
                amount
            ))

            db.commit()

            messagebox.showinfo(
                "Success",
                "Expense added successfully!"
            )

            self.description.delete(0, tk.END)
            self.amount.delete(0, tk.END)
            self.loadexpenses()

        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    # -------- LOAD EXPENSES --------

    def loadexpenses(self):

        self.table.delete(*self.table.get_children())

        cur.execute("""
            SELECT * FROM expenses
            ORDER BY expense_date DESC, id DESC""")

        records = cur.fetchall()

        for record in records:
            self.table.insert("", "end", values=record)

        self.updatetotal()

    # -------- TOTAL EXPENSES --------

    def updatetotal(self):

        cur.execute("SELECT SUM(amount) FROM expenses")
        total = cur.fetchone()[0] or 0

        self.totallabel.config(
            text=f"Total Expenses: ₹{total:,.2f}"
        )

    # -------- SEARCH --------

    def searchexpenses(self):

        keyword = self.search.get().strip()

        self.table.delete(*self.table.get_children())

        cur.execute("""
            SELECT * FROM expenses
            WHERE category LIKE ?
            OR description LIKE ?
            OR expense_date LIKE ?
            ORDER BY expense_date DESC, id DESC
        """, (
            f"%{keyword}%",
            f"%{keyword}%",
            f"%{keyword}%"
        ))

        records = cur.fetchall()

        for record in records:
            self.table.insert("", "end", values=record)

        self.updatetotal()

    # -------- DELETE EXPENSE --------

    def deleteexpense(self):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Select an expense first."
            )
            return

        answer = messagebox.askyesno(
            "Confirm",
            "Delete the selected expense?"
        )

        if answer:
            expenseid = self.table.item(
                selected[0], "values"
            )[0]

            cur.execute(
                "DELETE FROM expenses WHERE id=?",
                (expenseid,)
            )

            db.commit()
            self.loadexpenses()

            messagebox.showinfo(
                "Deleted",
                "Expense deleted successfully!"
            )

    # -------- CATEGORY SUMMARY --------

    def categorysummary(self):

        cur.execute("""
            SELECT category, SUM(amount)
            FROM expenses
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """)

        records = cur.fetchall()

        window = tk.Toplevel(self.root)
        window.title("Category Summary")
        window.geometry("350x400")
        window.configure(bg="white")

        tk.Label(
            window,
            text="EXPENSE SUMMARY",
            font=("Arial", 17, "bold"),
            bg="#17365d",
            fg="white",
            pady=15
        ).pack(fill="x")

        if not records:
            tk.Label(
                window,
                text="No expenses available.",
                font=("Arial", 12),
                bg="white"
            ).pack(pady=20)

        for category, amount in records:
            tk.Label(
                window,
                text=f"{category}: ₹{amount:,.2f}",
                font=("Arial", 12),
                bg="white",
                pady=8
            ).pack()


# -------- RUN APPLICATION --------

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
    db.close()
