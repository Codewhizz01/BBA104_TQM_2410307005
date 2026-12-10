import pandas as pd
from database.db import get_connection


def _run(sql):
    conn = get_connection()
    try:
        cur = conn.execute(sql)
        return [d[0] for d in cur.description], [tuple(r) for r in cur.fetchall()]
    finally:
        conn.close()


def overdue():
    return _run(
        "SELECT i.issue_id, b.title, m.name AS member, i.due_date, "
        "CAST(julianday('now') - julianday(i.due_date) AS INTEGER) AS days_overdue "
        "FROM issues i JOIN books b ON b.book_id=i.book_id "
        "JOIN members m ON m.member_id=i.member_id "
        "WHERE i.return_date IS NULL AND i.due_date < date('now') "
        "ORDER BY days_overdue DESC LIMIT 500")


def popular():
    return _run(
        "SELECT b.title, b.author, COUNT(*) AS times_issued "
        "FROM issues i JOIN books b ON b.book_id=i.book_id "
        "GROUP BY i.book_id ORDER BY times_issued DESC LIMIT 10")


def category_summary():
    return _run(
        "SELECT category, COUNT(*) AS titles, SUM(total_copies) AS copies, "
        "SUM(available_copies) AS available FROM books GROUP BY category ORDER BY titles DESC")


def export_csv(cols, rows, path):
    pd.DataFrame(rows, columns=cols).to_csv(path, index=False)