from database.db import get_connection


def stats():
    conn = get_connection()
    try:
        r = conn.execute(
            "SELECT (SELECT COUNT(*) FROM books) AS books,"
            "(SELECT COALESCE(SUM(total_copies),0) FROM books) AS copies,"
            "(SELECT COALESCE(SUM(available_copies),0) FROM books) AS available,"
            "(SELECT COUNT(*) FROM members) AS members,"
            "(SELECT COUNT(*) FROM issues WHERE return_date IS NULL) AS issued,"
            "(SELECT COUNT(*) FROM issues WHERE return_date IS NULL AND due_date < date('now')) AS overdue"
        ).fetchone()
        return dict(r)
    finally:
        conn.close()