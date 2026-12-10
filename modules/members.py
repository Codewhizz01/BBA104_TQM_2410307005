import sqlite3
from database.db import get_connection
from utils.validators import require, valid_email, valid_phone
from utils.logger import log


def add_member(name, email, phone):
    name, email, phone = require(name, "Name"), valid_email(email), valid_phone(phone)
    conn = get_connection()
    try:
        conn.execute("INSERT INTO members(name,email,phone) VALUES(?,?,?)", (name, email, phone))
        conn.commit()
        log.info(f"Member added: {email}")
    except sqlite3.IntegrityError:
        raise ValueError("A member with this email already exists")
    finally:
        conn.close()


def update_member(member_id, name, email, phone):
    name, email, phone = require(name, "Name"), valid_email(email), valid_phone(phone)
    conn = get_connection()
    try:
        conn.execute("UPDATE members SET name=?,email=?,phone=? WHERE member_id=?",
                     (name, email, phone, member_id))
        conn.commit()
    except sqlite3.IntegrityError:
        raise ValueError("Another member already uses this email")
    finally:
        conn.close()


def delete_member(member_id):
    conn = get_connection()
    try:
        if conn.execute("SELECT 1 FROM issues WHERE member_id=? LIMIT 1", (member_id,)).fetchone():
            raise ValueError("Member has issue history and cannot be deleted")
        conn.execute("DELETE FROM members WHERE member_id=?", (member_id,))
        conn.commit()
    finally:
        conn.close()


def list_members():
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM members ORDER BY name LIMIT 500").fetchall()
    finally:
        conn.close()