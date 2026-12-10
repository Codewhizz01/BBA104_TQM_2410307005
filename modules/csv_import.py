import random
import pandas as pd
from database.db import get_connection
from utils.validators import require, valid_isbn, valid_copies

REQUIRED = ["isbn", "title", "author", "category", "copies"]
INSERT = ("INSERT OR IGNORE INTO books(isbn,title,author,category,total_copies,available_copies) "
          "VALUES(?,?,?,?,?,?)")


def import_books(path):
    df = pd.read_csv(path, dtype=str).fillna("")
    df.columns = [c.strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("CSV is missing columns: " + ", ".join(missing))
    good, errors, seen = [], [], set()
    for i, r in df.iterrows():
        try:
            isbn = valid_isbn(r["isbn"])
            copies = valid_copies(r["copies"])
            if isbn in seen:
                raise ValueError("duplicate ISBN in file")
            seen.add(isbn)
            good.append((isbn, require(r["title"], "Title"), require(r["author"], "Author"),
                         require(r["category"], "Category"), copies, copies))
        except ValueError as e:
            errors.append(f"Row {i + 2}: {e}")
    conn = get_connection()
    try:
        before = conn.total_changes
        conn.executemany(INSERT, good)
        conn.commit()
        inserted = conn.total_changes - before
    finally:
        conn.close()
    return inserted, len(df) - inserted, errors


def seed_sample_books(n=10000):
    cats = ["Fiction", "Science", "Technology", "History", "Biography", "Mathematics", "Law", "Business"]
    base = random.randint(10 ** 8, 9 * 10 ** 8)
    rows = []
    for i in range(n):
        c = random.randint(1, 5)
        rows.append((f"978{base + i:010d}", f"Sample Book {i + 1}",
                     f"Author {random.randint(1, 500)}", random.choice(cats), c, c))
    conn = get_connection()
    try:
        before = conn.total_changes
        conn.executemany(INSERT, rows)
        conn.commit()
        return conn.total_changes - before
    finally:
        conn.close()