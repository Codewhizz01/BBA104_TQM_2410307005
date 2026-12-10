import re


def require(value, field):
    if value is None or str(value).strip() == "":
        raise ValueError(f"{field} is required")
    return str(value).strip()


def valid_isbn(isbn):
    isbn = require(isbn, "ISBN").replace("-", "")
    if not (isbn.isdigit() and len(isbn) in (10, 13)):
        raise ValueError("ISBN must be 10 or 13 digits")
    return isbn


def valid_email(email):
    email = require(email, "Email")
    if not re.match(r"^[\w.+-]+@[\w-]+\.[\w.-]+$", email):
        raise ValueError("Invalid email format")
    return email


def valid_phone(phone):
    phone = require(phone, "Phone")
    if not (phone.isdigit() and len(phone) == 10):
        raise ValueError("Phone must be exactly 10 digits")
    return phone


def valid_copies(n):
    try:
        n = int(n)
    except (TypeError, ValueError):
        raise ValueError("Copies must be a number")
    if n < 1:
        raise ValueError("Copies must be at least 1")
    return n