"""
Smart Queue Management System - University Desktop Prototype
Requirements: Python 3.9+ (Tkinter and SQLite are included with most Python installs).
Run: python smart_queue.py
Data is stored locally in smart_queue.db beside this file.
"""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import csv
from pathlib import Path

DB_PATH = Path(__file__).with_name("smart_queue.db")
DEPARTMENTS = ["Admissions", "Registry", "Finance", "Student Affairs", "ICT Support"]

class QueueApp:
    def __init__(self, root):
        self.root = root
        self.root.title("University Smart Queue Management System")
        self.root.geometry("1050x700")
        self.root.minsize(900, 600)
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.setup_db()
        self.style()
        self.build_ui()
        self.refresh()

    def setup_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_no TEXT UNIQUE NOT NULL,
                student_name TEXT NOT NULL,
                department TEXT NOT NULL,
                created_at TEXT NOT NULL,
                called_at TEXT,
                completed_at TEXT,
                status TEXT NOT NULL DEFAULT 'Waiting'
            )
        """)
        self.conn.commit()

    def style(self):
        self.root.configure(bg="#f3f6fa")
        style = ttk.Style()
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=7)
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), background="#f3f6fa", foreground="#17365d")
        style.configure("Sub.TLabel", font=("Segoe UI", 10), background="#f3f6fa", foreground="#536273")
        style.configure("Card.TLabel", font=("Segoe UI", 17, "bold"), background="white", foreground="#17365d")
        style.configure("CardSmall.TLabel", font=("Segoe UI", 9), background="white", foreground="#536273")

    def build_ui(self):
        header = ttk.Frame(self.root, padding=(20, 18))
        header.pack(fill="x")
        ttk.Label(header, text="University Smart Queue", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="A desktop tool for organising student services and improving service delivery",
                  style="Sub.TLabel").pack(anchor="w", pady=(4, 0))

        cards = ttk.Frame(self.root, padding=(18, 4))
        cards.pack(fill="x")
        self.metric_vars = {}
        for key, label in [("waiting", "WAITING"), ("serving", "CALLED / SERVING"), ("completed", "COMPLETED TODAY")]:
            card = tk.Frame(cards, bg="white", bd=1, relief="solid", padx=18, pady=12)
            card.pack(side="left", fill="x", expand=True, padx=5)
            tk.Label(card, text=label, bg="white", fg="#536273", font=("Segoe UI", 9, "bold")).pack(anchor="w")
            var = tk.StringVar(value="0")
            self.metric_vars[key] = var
            tk.Label(card, textvariable=var, bg="white", fg="#17365d", font=("Segoe UI", 22, "bold")).pack(anchor="w")

        body = ttk.Frame(self.root, padding=18)
        body.pack(fill="both", expand=True)
        left = ttk.LabelFrame(body, text="Register a student", padding=14)
        left.pack(side="left", fill="y", padx=(0, 12))
        ttk.Label(left, text="Student name").pack(anchor="w")
        self.name_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.name_var, width=27).pack(fill="x", pady=(4, 12))
        ttk.Label(left, text="Service department").pack(anchor="w")
        self.dept_var = tk.StringVar(value=DEPARTMENTS[0])
        ttk.Combobox(left, textvariable=self.dept_var, values=DEPARTMENTS, state="readonly", width=24).pack(fill="x", pady=(4, 12))
        ttk.Button(left, text="Generate queue ticket", command=self.add_ticket).pack(fill="x", pady=4)
        ttk.Separator(left).pack(fill="x", pady=14)
        ttk.Label(left, text="Queue actions", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 6))
        ttk.Button(left, text="Call next student", command=self.call_next).pack(fill="x", pady=4)
        ttk.Button(left, text="Mark selected as completed", command=self.complete_selected).pack(fill="x", pady=4)
        ttk.Button(left, text="Refresh queue", command=self.refresh).pack(fill="x", pady=4)
        ttk.Button(left, text="Export report (CSV)", command=self.export_csv).pack(fill="x", pady=4)
        ttk.Label(left, text="Prototype note: use fictional student data\nfor demonstrations.", foreground="#9a5b16",
                  wraplength=205).pack(anchor="w", pady=(18, 0))

        right = ttk.Frame(body)
        right.pack(side="left", fill="both", expand=True)
        filterbar = ttk.Frame(right)
        filterbar.pack(fill="x", pady=(0, 8))
        ttk.Label(filterbar, text="Department filter:").pack(side="left")
        self.filter_var = tk.StringVar(value="All departments")
        ttk.Combobox(filterbar, textvariable=self.filter_var,
                     values=["All departments"] + DEPARTMENTS, state="readonly", width=22).pack(side="left", padx=8)
        self.filter_var.trace_add("write", lambda *_: self.refresh())

        columns = ("ticket", "student", "department", "created", "status")
        self.tree = ttk.Treeview(right, columns=columns, show="headings", selectmode="browse")
        headings = {"ticket":"Ticket", "student":"Student", "department":"Department", "created":"Registered", "status":"Status"}
        widths = {"ticket":85, "student":155, "department":145, "created":155, "status":100}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="w")
        self.tree.pack(fill="both", expand=True)
        self.tree.tag_configure("Waiting", foreground="#9a5b16")
        self.tree.tag_configure("Serving", foreground="#1d5c9b")
        self.tree.tag_configure("Completed", foreground="#237443")
        self.now_label = ttk.Label(right, text="Select a waiting ticket to manage it.", style="Sub.TLabel")
        self.now_label.pack(anchor="w", pady=8)

    def add_ticket(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("Missing information", "Enter the student's name.")
            return
        dept = self.dept_var.get()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        day = datetime.now().strftime("%y%m%d")
        cur = self.conn.execute("SELECT COUNT(*) AS n FROM tickets WHERE ticket_no LIKE ?", (f"{day}-%",))
        seq = cur.fetchone()["n"] + 1
        ticket = f"{day}-{seq:03d}"
        self.conn.execute("INSERT INTO tickets(ticket_no, student_name, department, created_at) VALUES(?,?,?,?)",
                          (ticket, name, dept, now))
        self.conn.commit()
        self.name_var.set("")
        self.refresh()
        messagebox.showinfo("Ticket created", f"Student registered successfully.\nQueue ticket: {ticket}")

    def call_next(self):
        dept_filter = self.filter_var.get()
        if dept_filter == "All departments":
            row = self.conn.execute("SELECT * FROM tickets WHERE status='Waiting' ORDER BY id LIMIT 1").fetchone()
        else:
            row = self.conn.execute("SELECT * FROM tickets WHERE status='Waiting' AND department=? ORDER BY id LIMIT 1",
                                    (dept_filter,)).fetchone()
        if not row:
            messagebox.showinfo("Queue", "There are no waiting students in this selection.")
            return
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.conn.execute("UPDATE tickets SET status='Serving', called_at=? WHERE id=?", (now, row["id"]))
        self.conn.commit()
        self.refresh()
        messagebox.showinfo("Now serving", f"Please attend to {row['student_name']} ({row['ticket_no']})")

    def complete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select a ticket", "Choose a ticket from the queue first.")
            return
        ticket_id = int(selected[0])
        row = self.conn.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if row["status"] == "Completed":
            messagebox.showinfo("Queue", "This ticket is already completed.")
            return
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.conn.execute("UPDATE tickets SET status='Completed', completed_at=? WHERE id=?", (now, ticket_id))
        self.conn.commit()
        self.refresh()

    def refresh(self):
        if not hasattr(self, "tree"): return
        for item in self.tree.get_children(): self.tree.delete(item)
        dept_filter = self.filter_var.get() if hasattr(self, "filter_var") else "All departments"
        sql = "SELECT * FROM tickets"
        args = ()
        if dept_filter != "All departments":
            sql += " WHERE department=?"
            args = (dept_filter,)
        sql += " ORDER BY CASE status WHEN 'Serving' THEN 0 WHEN 'Waiting' THEN 1 ELSE 2 END, id"
        rows = self.conn.execute(sql, args).fetchall()
        for row in rows:
            self.tree.insert("", "end", iid=str(row["id"]),
                values=(row["ticket_no"], row["student_name"], row["department"], row["created_at"], row["status"]),
                tags=(row["status"],))
        today = datetime.now().strftime("%Y-%m-%d")
        self.metric_vars["waiting"].set(str(self.conn.execute("SELECT COUNT(*) FROM tickets WHERE status='Waiting'").fetchone()[0]))
        self.metric_vars["serving"].set(str(self.conn.execute("SELECT COUNT(*) FROM tickets WHERE status='Serving'").fetchone()[0]))
        self.metric_vars["completed"].set(str(self.conn.execute("SELECT COUNT(*) FROM tickets WHERE status='Completed' AND completed_at LIKE ?", (today+"%",)).fetchone()[0]))

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
                                            initialfile="university_queue_report.csv")
        if not path: return
        rows = self.conn.execute("SELECT ticket_no, student_name, department, created_at, called_at, completed_at, status FROM tickets ORDER BY id").fetchall()
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Ticket", "Student", "Department", "Registered", "Called", "Completed", "Status"])
            writer.writerows([tuple(row) for row in rows])
        messagebox.showinfo("Report exported", f"CSV report saved to:\n{path}")

    def close(self):
        self.conn.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = QueueApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
