import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from config import APP_TITLE
from modules import books, members, issues, search, csv_import, reports, dashboard
from utils.logger import log

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

PAGE = 100
BG, CARD, ACCENT = "#0f172a", "#1e293b", "#06b6d4"
TEXT, MUTED, GREEN, RED, AMBER = "#e2e8f0", "#94a3b8", "#22c55e", "#ef4444", "#f59e0b"


def style_tree():
    s = ttk.Style()
    s.theme_use("clam")
    s.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                rowheight=26, borderwidth=0)
    s.configure("Treeview.Heading", background="#334155", foreground=TEXT,
                relief="flat", font=("Segoe UI", 10, "bold"))
    s.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", BG)])


def make_tree(parent, cols, widths=None, height=12):
    frame = tk.Frame(parent, bg=BG)
    tree = ttk.Treeview(frame, columns=cols, show="headings", height=height)
    for i, c in enumerate(cols):
        tree.heading(c, text=c.replace("_", " ").title())
        tree.column(c, width=widths[i] if widths else 130, anchor="w")
    sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    return frame, tree


def make_form(parent, labels):
    fields = {}
    for i, label in enumerate(labels):
        parent.grid_columnconfigure(i, weight=1)
        ctk.CTkLabel(parent, text=label, text_color=MUTED, font=("Segoe UI", 11)).grid(
            row=0, column=i, padx=8, pady=(10, 0), sticky="w")
        var = tk.StringVar()
        fields[label] = var
        ctk.CTkEntry(parent, textvariable=var).grid(row=1, column=i, padx=8, pady=(0, 10), sticky="ew")
    return fields


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1200x720")
        self.configure(fg_color=BG)
        style_tree()
        self.page = 0
        self.sel_book = None
        self.sel_member = None
        self.book_rows, self.member_rows = {}, {}
        self.report_cols, self.report_rows = [], []
        self.last_search_ms = 0.0

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color=CARD, corner_radius=0, height=60)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        ctk.CTkLabel(header, text="BBAT104 TQM  |  Library Management System",
                     font=("Segoe UI", 20, "bold"), text_color=TEXT).pack(side="left", padx=20, pady=14)
        ctk.CTkLabel(header, text="Divya | 2410307005 | Goal: Q02 Improve Performance",
                     font=("Segoe UI", 12), text_color=ACCENT).pack(side="right", padx=20)

        side = ctk.CTkFrame(self, fg_color=CARD, corner_radius=0, width=210)
        side.grid(row=1, column=0, sticky="ns")
        ctk.CTkLabel(side, text="NAVIGATION", font=("Segoe UI", 11, "bold"),
                     text_color=MUTED).pack(pady=(20, 10), padx=20, anchor="w")
        self.content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.content.grid(row=1, column=1, sticky="nsew", padx=15, pady=15)

        self.pages, self.nav = {}, {}
        for name in ["Dashboard", "Books", "Members", "Issue / Return", "Reports"]:
            b = ctk.CTkButton(side, text=name, anchor="w", height=42, corner_radius=8,
                              fg_color="transparent", hover_color="#334155", text_color=TEXT,
                              font=("Segoe UI", 13, "bold"), command=lambda n=name: self.show(n))
            b.pack(fill="x", padx=12, pady=4)
            self.nav[name] = b
            self.pages[name] = ctk.CTkFrame(self.content, fg_color=BG)

        self.build_dashboard()
        self.build_books()
        self.build_members()
        self.build_issue()
        self.build_reports()
        self.show("Dashboard")

    # ---------- helpers ----------
    def btn(self, parent, text, cmd, color="#0891b2", width=110):
        hover = "#155e75" if color == "#0891b2" else "#334155"
        return ctk.CTkButton(parent, text=text, command=cmd, width=width, fg_color=color,
                             hover_color=hover, font=("Segoe UI", 12, "bold"))

    def safe(self, fn, *args):
        try:
            return fn(*args)
        except ValueError as e:
            messagebox.showwarning("Check input", str(e))
        except Exception:
            log.exception("Unexpected error")
            messagebox.showerror("Error", "Something went wrong. Details saved in data/error.log")

    def show(self, name):
        for n, f in self.pages.items():
            f.pack_forget()
            self.nav[n].configure(fg_color="transparent")
        self.pages[name].pack(fill="both", expand=True)
        self.nav[name].configure(fg_color=ACCENT)
        self.refresh_all()

    def refresh_all(self):
        self.safe(self.refresh_dashboard)
        self.safe(self.refresh_books)
        self.safe(self.refresh_members)
        self.safe(self.refresh_issues)

    # ---------- dashboard ----------
    def build_dashboard(self):
        p = self.pages["Dashboard"]
        top = ctk.CTkFrame(p, fg_color="transparent")
        top.pack(fill="x")
        ctk.CTkLabel(top, text="Executive Quality Dashboard (Q02 Performance Monitor)",
                     font=("Segoe UI", 20, "bold"), text_color=TEXT).pack(side="left")
        self.btn(top, "Refresh", lambda: self.safe(self.refresh_dashboard)).pack(side="right")

        row = ctk.CTkFrame(p, fg_color="transparent")
        row.pack(fill="x", pady=12)
        self.stat_vars = {}
        items = [("books", "Total Titles", TEXT), ("copies", "Total Copies", TEXT),
                 ("available", "Available", GREEN), ("members", "Members", TEXT),
                 ("issued", "Issued Now", AMBER), ("overdue", "Overdue", RED)]
        for i, (key, label, color) in enumerate(items):
            row.grid_columnconfigure(i, weight=1, uniform="k")
            card = ctk.CTkFrame(row, fg_color=CARD, corner_radius=12)
            card.grid(row=0, column=i, padx=5, sticky="ew")
            ctk.CTkLabel(card, text=label, font=("Segoe UI", 12), text_color=MUTED).pack(
                anchor="w", padx=14, pady=(12, 0))
            var = tk.StringVar(value="0")
            self.stat_vars[key] = var
            ctk.CTkLabel(card, textvariable=var, font=("Segoe UI", 26, "bold"),
                         text_color=color).pack(anchor="w", padx=14, pady=(0, 12))

        chart_card = ctk.CTkFrame(p, fg_color=CARD, corner_radius=12)
        chart_card.pack(fill="both", expand=True)
        self.fig = Figure(figsize=(9, 3.6), dpi=90)
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_card)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)
        self.perf_var = tk.StringVar()
        ctk.CTkLabel(p, textvariable=self.perf_var, font=("Segoe UI", 12),
                     text_color=ACCENT).pack(pady=6)

    def refresh_dashboard(self):
        t = time.perf_counter()
        s = dashboard.stats()
        for k, v in s.items():
            self.stat_vars[k].set(f"{v:,}")
        ms = (time.perf_counter() - t) * 1000
        self.perf_var.set(f"Dashboard loaded in {ms:.1f} ms   |   Last search: "
                          f"{self.last_search_ms:.1f} ms   |   Target: under 100 ms")
        self.draw_charts()

    def draw_charts(self):
        cols, rows = reports.category_summary()
        s = dashboard.stats()
        self.fig.clear()
        self.fig.patch.set_facecolor(CARD)
        ax1 = self.fig.add_subplot(121)
        ax2 = self.fig.add_subplot(122)
        for ax in (ax1, ax2):
            ax.set_facecolor(CARD)
        if s["copies"]:
            avail = s["available"]
            ax1.pie([avail, s["copies"] - avail], colors=[ACCENT, RED], startangle=90,
                    wedgeprops=dict(width=0.38, edgecolor=CARD))
            ax1.text(0, 0, f"{avail / s['copies'] * 100:.1f}%\nAvailable", ha="center",
                     va="center", color=TEXT, fontsize=12, fontweight="bold")
        else:
            ax1.text(0.5, 0.5, "No data yet", ha="center", color=TEXT)
            ax1.axis("off")
        ax1.set_title("Copy Availability", color=TEXT, fontsize=11, fontweight="bold")
        if rows:
            ax2.bar([r[0] for r in rows], [r[1] for r in rows], color=ACCENT)
            ax2.tick_params(axis="x", colors=TEXT, labelsize=8, rotation=35)
            ax2.tick_params(axis="y", colors=TEXT, labelsize=8)
            for sp in ax2.spines.values():
                sp.set_color("#475569")
        else:
            ax2.text(0.5, 0.5, "No data yet", ha="center", color=TEXT)
            ax2.axis("off")
        ax2.set_title("Titles by Category", color=TEXT, fontsize=11, fontweight="bold")
        self.fig.tight_layout()
        self.canvas.draw()

    # ---------- books ----------
    def build_books(self):
        p = self.pages["Books"]
        top = ctk.CTkFrame(p, fg_color="transparent")
        top.pack(fill="x", pady=(0, 8))
        self.q = tk.StringVar()
        ctk.CTkLabel(top, text="Search:", text_color=TEXT).pack(side="left", padx=(0, 6))
        e = ctk.CTkEntry(top, textvariable=self.q, width=320)
        e.pack(side="left")
        e.bind("<Return>", lambda ev: self.search_books())
        self.btn(top, "Search", self.search_books).pack(side="left", padx=6)
        self.btn(top, "Prev", lambda: self.change_page(-1), "#475569", 70).pack(side="left")
        self.btn(top, "Next", lambda: self.change_page(1), "#475569", 70).pack(side="left", padx=6)
        self.search_info = tk.StringVar()
        ctk.CTkLabel(top, textvariable=self.search_info, text_color=ACCENT).pack(side="left", padx=10)

        frame, self.book_tree = make_tree(
            p, ("id", "isbn", "title", "author", "category", "total", "available"),
            (50, 130, 280, 170, 110, 60, 80))
        frame.pack(fill="both", expand=True)
        self.book_tree.bind("<<TreeviewSelect>>", self.pick_book)

        form = ctk.CTkFrame(p, fg_color=CARD, corner_radius=12)
        form.pack(fill="x", pady=8)
        self.bf = make_form(form, ["ISBN", "Title", "Author", "Category", "Copies"])
        btns = ctk.CTkFrame(p, fg_color="transparent")
        btns.pack(pady=4)
        for text, cmd, color in [("Add", self.add_book, "#0891b2"), ("Update", self.update_book, "#0891b2"),
                                 ("Delete", self.delete_book, "#b91c1c"), ("Clear", self.clear_book, "#475569"),
                                 ("Import CSV", self.import_csv, "#0891b2"),
                                 ("Load 10,000 Sample Books", self.seed, "#475569")]:
            w = 190 if "Sample" in text else 110
            self.btn(btns, text, lambda c=cmd: self.safe(c), color, w).pack(side="left", padx=4)

    def search_books(self):
        self.page = 0
        self.safe(self.refresh_books)

    def change_page(self, d):
        self.page = max(0, self.page + d)
        self.safe(self.refresh_books)

    def refresh_books(self):
        t = time.perf_counter()
        rows = search.search_books(self.q.get(), self.page * PAGE, PAGE)
        self.last_search_ms = (time.perf_counter() - t) * 1000
        self.book_tree.delete(*self.book_tree.get_children())
        self.book_rows = {str(r["book_id"]): r for r in rows}
        for r in rows:
            self.book_tree.insert("", "end", iid=str(r["book_id"]), values=tuple(r))
        self.search_info.set(f"Page {self.page + 1}: {len(rows)} rows in {self.last_search_ms:.1f} ms")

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
        p = self.pages["Members"]
        frame, self.mem_tree = make_tree(p, ("id", "name", "email", "phone", "joined"),
                                         (60, 220, 280, 140, 120), height=15)
        frame.pack(fill="both", expand=True)
        self.mem_tree.bind("<<TreeviewSelect>>", self.pick_member)
        form = ctk.CTkFrame(p, fg_color=CARD, corner_radius=12)
        form.pack(fill="x", pady=8)
        self.mf = make_form(form, ["Name", "Email", "Phone"])
        btns = ctk.CTkFrame(p, fg_color="transparent")
        btns.pack(pady=4)
        for text, cmd, color in [("Add", self.add_member, "#0891b2"), ("Update", self.update_member, "#0891b2"),
                                 ("Delete", self.delete_member, "#b91c1c"), ("Clear", self.clear_member, "#475569")]:
            self.btn(btns, text, lambda c=cmd: self.safe(c), color).pack(side="left", padx=4)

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
        p = self.pages["Issue / Return"]
        c1 = ctk.CTkFrame(p, fg_color=CARD, corner_radius=12)
        c1.pack(fill="x", pady=(0, 8))
        self.isf = make_form(c1, ["Book ID", "Member ID"])
        self.btn(c1, "Issue Book", lambda: self.safe(self.do_issue)).grid(row=1, column=2, padx=8, pady=(0, 10))
        c2 = ctk.CTkFrame(p, fg_color=CARD, corner_radius=12)
        c2.pack(fill="x", pady=(0, 8))
        self.rtf = make_form(c2, ["Issue ID"])
        self.btn(c2, "Return Book", lambda: self.safe(self.do_return), "#16a34a").grid(
            row=1, column=1, padx=8, pady=(0, 10))
        frame, self.iss_tree = make_tree(p, ("issue_id", "title", "member", "issue_date", "due_date"),
                                         (90, 320, 200, 120, 120), height=15)
        frame.pack(fill="both", expand=True)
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
        p = self.pages["Reports"]
        top = ctk.CTkFrame(p, fg_color="transparent")
        top.pack(fill="x", pady=(0, 8))
        for text, fn in [("Overdue Books", reports.overdue), ("Most Issued Books", reports.popular),
                         ("Category Summary", reports.category_summary)]:
            self.btn(top, text, lambda f=fn: self.safe(self.show_report, f), width=160).pack(side="left", padx=4)
        self.btn(top, "Export to CSV", lambda: self.safe(self.export_report), "#475569", 140).pack(side="left", padx=4)
        self.rep_info = tk.StringVar()
        ctk.CTkLabel(top, textvariable=self.rep_info, text_color=ACCENT).pack(side="left", padx=10)
        self.rep_holder = ctk.CTkFrame(p, fg_color=BG)
        self.rep_holder.pack(fill="both", expand=True)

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