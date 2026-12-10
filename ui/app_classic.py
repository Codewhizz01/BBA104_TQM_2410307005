import time
import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import ttk, messagebox, filedialog
from config import APP_TITLE
from modules import books, members, issues, search, csv_import, reports, dashboard
from utils.logger import log

PAGE = 100


def make_tree(parent, cols, widths=None, height=12):
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=height)
    for i, c in enumerate(cols):
        tree.heading(c, text=c.replace("_", " ").title())
        tree.column(c, width=widths[i] if widths else 120, anchor="w")
    sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    return frame, tree


def make_form(parent, labels):
    fields = {}
    for i, label in enumerate(labels):
        ttk.Label(parent, text=label).grid(row=0, column=i, padx=4, sticky="w")
        var = tk.StringVar()
        fields[label] = var
        ttk.Entry(parent, textvariable=var, width=18).grid(row=1, column=i, padx=4, pady=2)
    return fields


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1050x640")
        self.page = 0
        self.sel_book = None
        self.sel_member = None
        self.book_rows, self.member_rows = {}, {}
        self.report_cols, self.report_rows = [], []

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True)
        self.t_dash, self.t_books, self.t_mem, self.t_iss, self.t_rep = [ttk.Frame(nb) for _ in range(5)]
        for f, name in zip([self.t_dash, self.t_books, self.t_mem, self.t_iss, self.t_rep],
                           ["Dashboard", "Books", "Members", "Issue / Return", "Reports"]):
            nb.add(f, text=name)

        self.build_dashboard()
        self.build_books()
        self.build_members()
        self.build_issue()
        self.build_reports()
        nb.bind("<<NotebookTabChanged>>", lambda e: self.refresh_all())
        self.refresh_all()

    # ---------- helpers ----------
    def safe(self, fn, *args):
        try:
            return fn(*args)
        except ValueError as e:
            messagebox.showwarning("Check input", str(e))
        except Exception:
            log.exception("Unexpected error")
            messagebox.showerror("Error", "Something went wrong. Details saved in data/error.log")

    def refresh_all(self):
        self.safe(self.refresh_dashboard)
        self.safe(self.refresh_books)
        self.safe(self.refresh_members)
        self.safe(self.refresh_issues)

    # ---------- dashboard ----------
    def build_dashboard(self):
        self.stat_vars = {}
        grid = ttk.Frame(self.t_dash)
        grid.pack(pady=10)
        items = [("books", "Total Titles"), ("copies", "Total Copies"), ("available", "Available Copies"),
                 ("members", "Members"), ("issued", "Currently Issued"), ("overdue", "Overdue")]
        for i, (key, label) in enumerate(items):
            card = ttk.LabelFrame(grid, text=label)
            card.grid(row=i // 3, column=i % 3, padx=15, pady=15, ipadx=30, ipady=15)
            var = tk.StringVar(value="0")
            self.stat_vars[key] = var
            ttk.Label(card, textvariable=var, font=("Segoe UI", 22, "bold")).pack()
        ttk.Button(self.t_dash, text="Refresh", command=self.refresh_dashboard).pack()
        self.perf_var = tk.StringVar()
        ttk.Label(self.t_dash, textvariable=self.perf_var).pack(pady=10)
        self.fig = Figure(figsize=(9, 3.2), dpi=90)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.t_dash)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)

    def refresh_dashboard(self):
        t = time.perf_counter()
        s = dashboard.stats()
        for k, v in s.items():
            self.stat_vars[k].set(str(v))
        self.perf_var.set(f"Dashboard loaded in {(time.perf_counter() - t) * 1000:.1f} ms")
        self.draw_charts()

    def draw_charts(self):
        cols, rows = reports.category_summary()
        s = dashboard.stats()
        self.fig.clear()
        ax1 = self.fig.add_subplot(121)
        ax2 = self.fig.add_subplot(122)
        if rows:
            ax1.bar([r[0] for r in rows], [r[1] for r in rows], color="#4C78A8")
            ax1.set_title("Titles by Category")
            ax1.tick_params(axis="x", rotation=40, labelsize=8)
        else:
            ax1.text(0.5, 0.5, "No data yet", ha="center")
            ax1.axis("off")
        if s["copies"]:
            ax2.pie([s["available"], s["copies"] - s["available"]],
                    labels=["Available", "Issued"], autopct="%1.0f%%",
                    colors=["#59A14F", "#E15759"])
            ax2.set_title("Copy Availability")
        else:
            ax2.text(0.5, 0.5, "No data yet", ha="center")
            ax2.axis("off")
        self.fig.tight_layout()
        self.canvas.draw()

    # ---------- books ----------
    def build_books(self):
        top = ttk.Frame(self.t_books)
        top.pack(fill="x", padx=8, pady=6)
        self.q = tk.StringVar()
        e = ttk.Entry(top, textvariable=self.q, width=40)
        e.pack(side="left")
        e.bind("<Return>", lambda ev: self.search_books())
        ttk.Button(top, text="Search", command=self.search_books).pack(side="left", padx=4)
        ttk.Button(top, text="Prev", command=lambda: self.change_page(-1)).pack(side="left")
        ttk.Button(top, text="Next", command=lambda: self.change_page(1)).pack(side="left")
        self.search_info = tk.StringVar()
        ttk.Label(top, textvariable=self.search_info).pack(side="left", padx=10)

        frame, self.book_tree = make_tree(
            self.t_books, ("id", "isbn", "title", "author", "category", "total", "available"),
            (50, 120, 260, 160, 110, 60, 70))
        frame.pack(fill="both", expand=True, padx=8)
        self.book_tree.bind("<<TreeviewSelect>>", self.pick_book)

        form = ttk.Frame(self.t_books)
        form.pack(fill="x", padx=8, pady=6)
        self.bf = make_form(form, ["ISBN", "Title", "Author", "Category", "Copies"])
        btns = ttk.Frame(self.t_books)
        btns.pack(pady=4)
        for text, cmd in [("Add", self.add_book), ("Update", self.update_book), ("Delete", self.delete_book),
                          ("Clear", self.clear_book), ("Import CSV", self.import_csv),
                          ("Load 10,000 Sample Books", self.seed)]:
            ttk.Button(btns, text=text, command=lambda c=cmd: self.safe(c)).pack(side="left", padx=3)

    def search_books(self):
        self.page = 0
        self.safe(self.refresh_books)

    def change_page(self, d):
        self.page = max(0, self.page + d)
        self.safe(self.refresh_books)

    def refresh_books(self):
        t = time.perf_counter()
        rows = search.search_books(self.q.get(), self.page * PAGE, PAGE)
        ms = (time.perf_counter() - t) * 1000
        self.book_tree.delete(*self.book_tree.get_children())
        self.book_rows = {str(r["book_id"]): r for r in rows}
        for r in rows:
            self.book_tree.insert("", "end", iid=str(r["book_id"]), values=tuple(r))
        self.search_info.set(f"Page {self.page + 1}: {len(rows)} rows in {ms:.1f} ms")

    def pick_book(self, _e=None):
        sel = self.book_tree.selection()
        if not sel:
            return
        r = self.book_rows[sel[0]]
        self.sel_book = r["book_id"]
        for k, v in zip(["ISBN", "Title", "Author", "Category", "Copies"],
                        [r["isbn"], r["title"], r["author"], r["category"], r["total_copies"]]):
            self.bf[k].set(v)

    def _book_vals(self):
        return [self.bf[k].get() for k in ["ISBN", "Title", "Author", "Category", "Copies"]]

    def add_book(self):
        books.add_book(*self._book_vals())
        self.clear_book()
        self.refresh_all()

    def update_book(self):
        if not self.sel_book:
            raise ValueError("Select a book from the table first")
        books.update_book(self.sel_book, *self._book_vals())
        self.refresh_all()

    def delete_book(self):
        if not self.sel_book:
            raise ValueError("Select a book from the table first")
        if messagebox.askyesno("Confirm", "Delete this book?"):
            books.delete_book(self.sel_book)
            self.clear_book()
            self.refresh_all()

    def clear_book(self):
        self.sel_book = None
        for v in self.bf.values():
            v.set("")

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        t = time.perf_counter()
        ins, skipped, errs = csv_import.import_books(path)
        msg = f"Imported {ins}, skipped {skipped} in {(time.perf_counter() - t) * 1000:.0f} ms."
        if errs:
            msg += "\n\nIssues:\n" + "\n".join(errs[:5])
        messagebox.showinfo("CSV Import", msg)
        self.refresh_all()

    def seed(self):
        t = time.perf_counter()
        n = csv_import.seed_sample_books(10000)
        messagebox.showinfo("Sample data", f"Loaded {n} books in {time.perf_counter() - t:.2f} s")
        self.refresh_all()

    # ---------- members ----------
    def build_members(self):
        frame, self.mem_tree = make_tree(self.t_mem, ("id", "name", "email", "phone", "joined"),
                                         (50, 200, 260, 120, 110), height=15)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        self.mem_tree.bind("<<TreeviewSelect>>", self.pick_member)
        form = ttk.Frame(self.t_mem)
        form.pack(fill="x", padx=8)
        self.mf = make_form(form, ["Name", "Email", "Phone"])
        btns = ttk.Frame(self.t_mem)
        btns.pack(pady=6)
        for text, cmd in [("Add", self.add_member), ("Update", self.update_member),
                          ("Delete", self.delete_member), ("Clear", self.clear_member)]:
            ttk.Button(btns, text=text, command=lambda c=cmd: self.safe(c)).pack(side="left", padx=3)

    def refresh_members(self):
        rows = members.list_members()
        self.mem_tree.delete(*self.mem_tree.get_children())
        self.member_rows = {str(r["member_id"]): r for r in rows}
        for r in rows:
            self.mem_tree.insert("", "end", iid=str(r["member_id"]), values=tuple(r))

    def pick_member(self, _e=None):
        sel = self.mem_tree.selection()
        if not sel:
            return
        r = self.member_rows[sel[0]]
        self.sel_member = r["member_id"]
        self.mf["Name"].set(r["name"])
        self.mf["Email"].set(r["email"])
        self.mf["Phone"].set(r["phone"])

    def _mem_vals(self):
        return [self.mf[k].get() for k in ["Name", "Email", "Phone"]]

    def add_member(self):
        members.add_member(*self._mem_vals())
        self.clear_member()
        self.refresh_all()

    def update_member(self):
        if not self.sel_member:
            raise ValueError("Select a member from the table first")
        members.update_member(self.sel_member, *self._mem_vals())
        self.refresh_all()

    def delete_member(self):
        if not self.sel_member:
            raise ValueError("Select a member from the table first")
        if messagebox.askyesno("Confirm", "Delete this member?"):
            members.delete_member(self.sel_member)
            self.clear_member()
            self.refresh_all()

    def clear_member(self):
        self.sel_member = None
        for v in self.mf.values():
            v.set("")

    # ---------- issue / return ----------
    def build_issue(self):
        f1 = ttk.Frame(self.t_iss)
        f1.pack(fill="x", padx=8, pady=8)
        self.isf = make_form(f1, ["Book ID", "Member ID"])
        ttk.Button(f1, text="Issue Book", command=lambda: self.safe(self.do_issue)).grid(row=1, column=2, padx=8)
        f2 = ttk.Frame(self.t_iss)
        f2.pack(fill="x", padx=8)
        self.rtf = make_form(f2, ["Issue ID"])
        ttk.Button(f2, text="Return Book", command=lambda: self.safe(self.do_return)).grid(row=1, column=1, padx=8)
        frame, self.iss_tree = make_tree(self.t_iss, ("issue_id", "title", "member", "issue_date", "due_date"),
                                         (80, 300, 180, 110, 110), height=15)
        frame.pack(fill="both", expand=True, padx=8, pady=8)
        self.iss_tree.bind("<<TreeviewSelect>>", lambda e: self.rtf["Issue ID"].set(
            self.iss_tree.selection()[0] if self.iss_tree.selection() else ""))

    def refresh_issues(self):
        self.iss_tree.delete(*self.iss_tree.get_children())
        for r in issues.active_issues():
            self.iss_tree.insert("", "end", iid=str(r["issue_id"]), values=tuple(r))

    def do_issue(self):
        issues.issue_book(self.isf["Book ID"].get(), self.isf["Member ID"].get())
        messagebox.showinfo("Issued", "Book issued successfully")
        self.refresh_all()

    def do_return(self):
        fine = issues.return_book(self.rtf["Issue ID"].get())
        messagebox.showinfo("Returned", f"Book returned. Fine: Rs. {fine}")
        self.refresh_all()

    # ---------- reports ----------
    def build_reports(self):
        top = ttk.Frame(self.t_rep)
        top.pack(fill="x", padx=8, pady=8)
        for text, fn in [("Overdue Books", reports.overdue), ("Most Issued Books", reports.popular),
                         ("Category Summary", reports.category_summary)]:
            ttk.Button(top, text=text, command=lambda f=fn: self.safe(self.show_report, f)).pack(side="left", padx=4)
        ttk.Button(top, text="Export to CSV", command=lambda: self.safe(self.export_report)).pack(side="left", padx=4)
        self.rep_info = tk.StringVar()
        ttk.Label(top, textvariable=self.rep_info).pack(side="left", padx=10)
        self.rep_holder = ttk.Frame(self.t_rep)
        self.rep_holder.pack(fill="both", expand=True, padx=8)

    def show_report(self, fn):
        t = time.perf_counter()
        self.report_cols, self.report_rows = fn()
        ms = (time.perf_counter() - t) * 1000
        for w in self.rep_holder.winfo_children():
            w.destroy()
        frame, tree = make_tree(self.rep_holder, tuple(self.report_cols), height=18)
        frame.pack(fill="both", expand=True)
        for r in self.report_rows:
            tree.insert("", "end", values=r)
        self.rep_info.set(f"{len(self.report_rows)} rows in {ms:.1f} ms")

    def export_report(self):
        if not self.report_rows:
            raise ValueError("Generate a report first")
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if path:
            reports.export_csv(self.report_cols, self.report_rows, path)
            messagebox.showinfo("Exported", "Report saved")