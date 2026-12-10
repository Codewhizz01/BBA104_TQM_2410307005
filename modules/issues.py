from datetime import date, timedelta
from database.db import get_connection
from config import LOAN_DAYS, FINE_PER_DAY
from utils.logger import log

MAX_ACTIVE = 3


def issue_book(book_id, member_id):
    try:
        book_id, member_id = int(book_id), int(member_id)
    except (TypeError, ValueError):
        raise ValueError("Book ID and Member ID must be numbers")
    conn = get_connection()
    try:
        book = conn.execute("SELECT available_copies FROM books WHERE book_id=?", (book_id,)).fetchone()
        if not book:
            raise ValueError("Book not found")
        if not conn.execute("SELECT 1 FROM members WHERE member_id=?", (member_id,)).fetchone():
            raise ValueError("Member not found")
        if book["available_copies"] < 1:
            raise ValueError("No copies available")
        if conn.execute("SELECT 1 FROM issues WHERE book_id=? AND member_id=? AND return_date IS NULL",
                        (book_id, member_id)).fetchone():
            raise ValueError("Member already has this book")
        active = conn.execute("SELECT COUNT(*) c FROM issues WHERE member_id=? AND return_date IS NULL",
                              (member_id,)).fetchone()["c"]
        if active >= MAX_ACTIVE:
            raise ValueError(f"Member already has {MAX_ACTIVE} books issued")
        today = date.today()
        conn.execute("INSERT INTO issues(book_id,member_id,issue_date,due_date) VALUES(?,?,?,?)",
                     (book_id, member_id, today.isoformat(),
                      (today + timedelta(days=LOAN_DAYS)).isoformat()))
        conn.execute("UPDATE books SET available_copies=available_copies-1 WHERE book_id=?", (book_id,))
        conn.commit()
        log.info(f"Issued book {book_id} to member {member_id}")
    finally:
        conn.close()


def return_book(issue_id):
    try:
        issue_id = int(issue_id)
    except (TypeError, ValueError):
        raise ValueError("Issue ID must be a number")
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM issues WHERE issue_id=?", (issue_id,)).fetchone()
        if not row:
            raise ValueError("Issue record not found")
        if row["return_date"]:
            raise ValueError("This book is already returned")
        late_days = max(0, (date.today() - date.fromisoformat(row["due_date"])).days)
        fine = late_days * FINE_PER_DAY
        conn.execute("UPDATE issues SET return_date=?, fine=? WHERE issue_id=?",
                     (date.today().isoformat(), fine, issue_id))
        conn.execute("UPDATE books SET available_copies=available_copies+1 WHERE book_id=?",
                     (row["book_id"],))
        conn.commit()
        log.info(f"Returned issue {issue_id}, fine {fine}")
        return fine
    finally:
        conn.close()


def active_issues():
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT i.issue_id, b.title, m.name, i.issue_date, i.due_date "
            "FROM issues i JOIN books b ON b.book_id=i.book_id "
            "JOIN members m ON m.member_id=i.member_id "
            "WHERE i.return_date IS NULL ORDER BY i.due_date LIMIT 500").fetchall()
    finally:
        conn.close()