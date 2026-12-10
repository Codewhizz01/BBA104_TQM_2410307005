import sqlite3
from database.db import get_connection
from utils.validators import require, valid_isbn, valid_copies
from utils.logger import log


def _clean(isbn, title, author, category, copies):
    return (valid_isbn(isbn), require(title, "Title"), require(author, "Author"),
            require(category, "Category"), valid_copies(copies))


def add_book(isbn, title, author, category, copies):
    isbn, title, author, category, copies = _clean(isbn, title, author, category, copies)
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO books(isbn,title,author,category,total_copies,available_copies) "
            "VALUES(?,?,?,?,?,?)", (isbn, title, author, category, copies, copies))
        conn.commit()
        log.info(f"Book added: {isbn}")
    except sqlite3.IntegrityError:
        raise ValueError("Duplicate ISBN: this book already exists")
    finally:
        conn.close()


def update_book(book_id, isbn, title, author, category, copies):
    isbn, title, author, category, copies = _clean(isbn, title, author, category, copies)
    conn = get_connection()
    try:
        row = conn.execute("SELECT total_copies, available_copies FROM books WHERE book_id=?",
                           (book_id,)).fetchone()
        if not row:
            raise ValueError("Book not found")
        issued = row["total_copies"] - row["available_copies"]
        if copies < issued:
            raise ValueError(f"{issued} copies are currently issued; copies cannot be lower")
        conn.execute(
            "UPDATE books SET isbn=?,title=?,author=?,category=?,total_copies=?,"
            "available_copies=? WHERE book_id=?",
            (isbn, title, author, category, copies, copies - issued, book_id))
        conn.commit()
        log.info(f"Book updated: {book_id}")
    except sqlite3.IntegrityError:
        raise ValueError("Duplicate ISBN: another book already uses it")
    finally:
        conn.close()


def delete_book(book_id):
    conn = get_connection()
    try:
        if conn.execute("SELECT 1 FROM issues WHERE book_id=? LIMIT 1", (book_id,)).fetchone():
            raise ValueError("Book has issue history and cannot be deleted")
        conn.execute("DELETE FROM books WHERE book_id=?", (book_id,))
        conn.commit()
        log.info(f"Book deleted: {book_id}")
    finally:
        conn.close()