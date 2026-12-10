from database.db import get_connection

COLS = "book_id,isbn,title,author,category,total_copies,available_copies"


def search_books(keyword="", offset=0, limit=100):
    kw = keyword.strip()
    conn = get_connection()
    try:
        if kw:
            like = f"%{kw}%"
            return conn.execute(
                f"SELECT {COLS} FROM books WHERE isbn=? OR title LIKE ? OR author LIKE ? "
                "OR category LIKE ? ORDER BY title LIMIT ? OFFSET ?",
                (kw, like, like, like, limit, offset)).fetchall()
        return conn.execute(f"SELECT {COLS} FROM books ORDER BY title LIMIT ? OFFSET ?",
                            (limit, offset)).fetchall()
    finally:
        conn.close()