"""Student Allowance Budget Manager (#22)

A complete single-file desktop app built with Python's standard-library Tkinter.
Run with: python student_allowance_budget_manager.py
Data is saved automatically to student_allowance_data.json beside this file.
"""

import json
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import messagebox, ttk


APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "student_allowance_data.json"
CURRENCY = "₱"
CATEGORIES = ["Food", "Transportation", "School", "Personal", "Savings", "Other"]

COLORS = {
    "background": "#f7f5fa",
    "surface": "#ffffff",
    "ink": "#3d3450",
    "muted": "#81788e",
    "green": "#75619a",
    "green_dark": "#5e4c83",
    "green_soft": "#eee8f6",
    "border": "#e9e4ef",
    "red": "#986b88",
    "red_soft": "#f2edf5",
    "gold": "#aa94c8",
}


def money(value):
    return f"{CURRENCY}{value:,.2f}"


def load_data():
    if not DATA_FILE.exists():
        return {"allowance": 0.0, "expenses": []}
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        allowance = float(data.get("allowance", 0))
        expenses = data.get("expenses", [])
        if not isinstance(expenses, list):
            expenses = []
        return {
            "allowance": max(0, allowance),
            "expenses": [
                item for item in expenses
                if isinstance(item, dict)
                and isinstance(item.get("amount"), (int, float))
                and float(item["amount"]) > 0
            ],
        }
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return {"allowance": 0.0, "expenses": []}


class AllowanceApp:
    def __init__(self, root):
        self.root = root
        self.data = load_data()
        self.root.title("Student Allowance Budget Manager")
        self.root.geometry("940x700")
        self.root.minsize(760, 620)
        self.root.configure(bg=COLORS["background"])
        self.configure_styles()
        self.build_ui()
        self.render_expenses()
        self.update_summary()

    def configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview", background=COLORS["surface"], fieldbackground=COLORS["surface"],
            foreground=COLORS["ink"], rowheight=34, borderwidth=0, font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading", background="#f2eff6", foreground=COLORS["muted"],
            relief="flat", font=("Segoe UI", 8, "bold"), padding=(8, 9),
        )
        style.map("Treeview", background=[("selected", "#e9e1f2")], foreground=[("selected", COLORS["ink"])])
        style.configure("TCombobox", padding=7, fieldbackground="white", background="white")

    def build_ui(self):
        outer = tk.Frame(self.root, bg=COLORS["background"], padx=24, pady=18)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg=COLORS["background"])
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="STUDENT MONEY PLANNER", bg=COLORS["background"], fg=COLORS["green"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        title_row = tk.Frame(header, bg=COLORS["background"])
        title_row.pack(fill="x", pady=(4, 0))
        tk.Label(title_row, text="Allowance Budget Manager", bg=COLORS["background"], fg=COLORS["ink"],
                 font=("Segoe UI", 22, "bold")).pack(side="left")
        tk.Label(title_row, text=date.today().strftime("%A, %B %d, %Y"), bg=COLORS["background"], fg=COLORS["muted"],
                 font=("Segoe UI", 9)).pack(side="right", anchor="s", pady=(0, 4))
        tk.Label(header, text="Track your allowance, record spending, and see what is left.",
                 bg=COLORS["background"], fg=COLORS["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 0))

        cards = tk.Frame(outer, bg=COLORS["background"])
        cards.pack(fill="x", pady=(0, 14))
        self.allowance_card = self.make_summary_card(cards, "Allowance / budget", "#eee8f6")
        self.spent_card = self.make_summary_card(cards, "Total spent", "#f1eee5")
        self.remaining_card = self.make_summary_card(cards, "Money remaining", "#e9efec")
        self.allowance_card[0].pack(side="left", fill="both", expand=True, padx=(0, 6))
        self.spent_card[0].pack(side="left", fill="both", expand=True, padx=6)
        self.remaining_card[0].pack(side="left", fill="both", expand=True, padx=(6, 0))

        budget_panel = self.panel(outer)
        budget_panel.pack(fill="x", pady=(0, 12))
        tk.Label(budget_panel, text="SET YOUR ALLOWANCE", bg="white", fg=COLORS["green"],
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=0, sticky="w", columnspan=3)
        tk.Label(budget_panel, text="Allowance amount", bg="white", fg=COLORS["ink"],
                 font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="w", pady=(10, 4))
        self.allowance_entry = tk.Entry(budget_panel, font=("Segoe UI", 10), relief="solid", bd=1,
                                        highlightthickness=1, highlightbackground=COLORS["border"],
                                        highlightcolor=COLORS["green"], width=22)
        self.allowance_entry.grid(row=2, column=0, sticky="ew", ipady=7, padx=(0, 9))
        self.allowance_entry.insert(0, f"{self.data['allowance']:.2f}" if self.data["allowance"] else "")
        tk.Label(budget_panel, text="Update this when you receive a new allowance.", bg="white", fg=COLORS["muted"],
                 font=("Segoe UI", 8)).grid(row=3, column=0, sticky="w", pady=(5, 0))
        self.button(budget_panel, "Save allowance", self.save_allowance).grid(row=2, column=1, padx=2, sticky="ew")
        self.status_label = tk.Label(budget_panel, text="", bg="white", fg=COLORS["muted"],
                                     font=("Segoe UI", 9, "bold"))
        self.status_label.grid(row=2, column=2, sticky="e", padx=(12, 0))
        budget_panel.grid_columnconfigure(0, weight=1)

        content = tk.Frame(outer, bg=COLORS["background"])
        content.pack(fill="both", expand=True)
        add_panel = self.panel(content)
        add_panel.pack(side="left", fill="y", padx=(0, 7))
        add_panel.configure(width=270)
        add_panel.pack_propagate(False)
        tk.Label(add_panel, text="ADD AN EXPENSE", bg="white", fg=COLORS["green"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.add_field(add_panel, "What did you spend on?", "expense_name", "e.g. Lunch")
        tk.Label(add_panel, text="Category", bg="white", fg=COLORS["ink"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(11, 4))
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        ttk.Combobox(add_panel, textvariable=self.category_var, values=CATEGORIES, state="readonly").pack(fill="x", ipady=3)
        self.add_field(add_panel, "Amount", "expense_amount", "e.g. 85.00")
        tk.Label(add_panel, text="Date", bg="white", fg=COLORS["ink"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(11, 4))
        self.date_entry = tk.Entry(add_panel, font=("Segoe UI", 10), relief="solid", bd=1,
                                   highlightthickness=1, highlightbackground=COLORS["border"],
                                   highlightcolor=COLORS["green"])
        self.date_entry.pack(fill="x", ipady=7)
        self.date_entry.insert(0, date.today().isoformat())
        self.button(add_panel, "+  Add expense", self.add_expense, primary=True).pack(fill="x", pady=(17, 0))
        tk.Label(add_panel, text="Your records are saved automatically on this computer.",
                 bg="white", fg=COLORS["muted"], font=("Segoe UI", 8), wraplength=220,
                 justify="left").pack(anchor="w", pady=(15, 0))

        history_panel = self.panel(content)
        history_panel.pack(side="left", fill="both", expand=True, padx=(7, 0))
        history_header = tk.Frame(history_panel, bg="white")
        history_header.pack(fill="x", pady=(0, 10))
        tk.Label(history_header, text="SPENDING HISTORY", bg="white", fg=COLORS["green"],
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        self.delete_button = tk.Button(history_header, text="Delete selected", command=self.delete_selected,
                                       bg="white", fg=COLORS["red"], activebackground=COLORS["red_soft"],
                                       relief="flat", font=("Segoe UI", 8, "bold"), cursor="hand2")
        self.delete_button.pack(side="right")
        table_wrap = tk.Frame(history_panel, bg="white")
        table_wrap.pack(fill="both", expand=True)
        columns = ("date", "description", "category", "amount")
        self.table = ttk.Treeview(table_wrap, columns=columns, show="headings", selectmode="extended")
        headings = {"date": "DATE", "description": "DESCRIPTION", "category": "CATEGORY", "amount": "AMOUNT"}
        widths = {"date": 85, "description": 155, "category": 95, "amount": 95}
        for col in columns:
            self.table.heading(col, text=headings[col])
            self.table.column(col, width=widths[col], anchor="w" if col != "amount" else "e", stretch=col == "description")
        scrollbar = ttk.Scrollbar(table_wrap, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.warning_label = tk.Label(outer, text="", bg=COLORS["background"], fg=COLORS["red"],
                                      font=("Segoe UI", 9, "bold"), anchor="w")
        self.warning_label.pack(fill="x", pady=(9, 0))

    def make_summary_card(self, parent, title, tint):
        frame = tk.Frame(parent, bg=COLORS["surface"], highlightthickness=1, highlightbackground=COLORS["border"], padx=14, pady=11)
        tk.Label(frame, text=title, bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 8)).pack(anchor="w")
        value = tk.Label(frame, text=f"{CURRENCY}0.00", bg=COLORS["surface"], fg=COLORS["ink"], font=("Segoe UI", 17, "bold"))
        value.pack(anchor="w", pady=(3, 0))
        return frame, value

    def panel(self, parent):
        return tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground=COLORS["border"], padx=16, pady=14)

    def button(self, parent, text, command, primary=False):
        return tk.Button(parent, text=text, command=command,
                         bg=COLORS["green"] if primary else COLORS["green_soft"],
                         fg="white" if primary else COLORS["green_dark"],
                         activebackground=COLORS["green_dark"], activeforeground="white",
                         relief="flat", padx=12, pady=8, font=("Segoe UI", 9, "bold"), cursor="hand2")

    def add_field(self, parent, label, key, placeholder):
        tk.Label(parent, text=label, bg="white", fg=COLORS["ink"], font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(11, 4))
        entry = tk.Entry(parent, font=("Segoe UI", 10), relief="solid", bd=1,
                         highlightthickness=1, highlightbackground=COLORS["border"],
                         highlightcolor=COLORS["green"])
        entry.pack(fill="x", ipady=7)
        entry.insert(0, "")
        entry.configure(fg="#81788e")
        entry.insert(0, "")
        setattr(self, key, entry)

    def save(self):
        try:
            with DATA_FILE.open("w", encoding="utf-8") as file:
                json.dump(self.data, file, indent=2, ensure_ascii=False)
        except OSError as error:
            messagebox.showerror("Could not save", f"The data file could not be saved.\n\n{error}")

    def save_allowance(self):
        raw = self.allowance_entry.get().strip().replace(",", "")
        try:
            amount = float(raw)
            if amount < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Check allowance", "Enter a valid amount of zero or more.")
            self.allowance_entry.focus_set()
            return
        self.data["allowance"] = amount
        self.save()
        self.update_summary()

    def add_expense(self):
        description = self.expense_name.get().strip()
        raw_amount = self.expense_amount.get().strip().replace(",", "")
        date_text = self.date_entry.get().strip()
        try:
            amount = float(raw_amount)
            datetime.strptime(date_text, "%Y-%m-%d")
            if not description or amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Check expense", "Enter a description, a valid date (YYYY-MM-DD), and an amount greater than zero.")
            return

        self.data["expenses"].append({
            "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
            "date": date_text,
            "description": description,
            "category": self.category_var.get(),
            "amount": amount,
        })
        self.save()
        self.expense_name.delete(0, "end")
        self.expense_amount.delete(0, "end")
        self.expense_name.focus_set()
        self.render_expenses()
        self.update_summary()

    def delete_selected(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("Select an expense", "Select one or more rows to delete.")
            return
        if not messagebox.askyesno("Delete expenses", f"Delete {len(selected)} selected expense(s)?"):
            return
        selected_ids = set(selected)
        self.data["expenses"] = [item for item in self.data["expenses"] if item.get("id") not in selected_ids]
        self.save()
        self.render_expenses()
        self.update_summary()

    def render_expenses(self):
        for row in self.table.get_children():
            self.table.delete(row)
        ordered = sorted(self.data["expenses"], key=lambda item: (item.get("date", ""), item.get("id", "")), reverse=True)
        for item in ordered:
            self.table.insert("", "end", iid=str(item["id"]), values=(
                item.get("date", ""), item.get("description", ""), item.get("category", "Other"), money(float(item.get("amount", 0)))
            ))

    def update_summary(self):
        allowance = float(self.data.get("allowance", 0))
        spent = sum(float(item.get("amount", 0)) for item in self.data["expenses"])
        remaining = allowance - spent
        self.allowance_card[1].configure(text=money(allowance))
        self.spent_card[1].configure(text=money(spent))
        self.remaining_card[1].configure(text=money(remaining), fg=COLORS["red"] if remaining < 0 else COLORS["ink"])
        if allowance <= 0:
            self.status_label.configure(text="Set an allowance to begin", fg=COLORS["muted"])
            self.warning_label.configure(text="Add your allowance amount to see your remaining balance and spending limit.")
        elif remaining < 0:
            self.status_label.configure(text="Over your allowance", fg=COLORS["red"])
            self.warning_label.configure(text=f"You have spent {money(abs(remaining))} over your allowance. Review your expenses.")
        else:
            used = (spent / allowance * 100) if allowance else 0
            self.status_label.configure(text=f"{used:.0f}% of allowance used", fg=COLORS["green_dark"])
            self.warning_label.configure(text=f"You have {money(remaining)} left to spend.")


def main():
    root = tk.Tk()
    AllowanceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
