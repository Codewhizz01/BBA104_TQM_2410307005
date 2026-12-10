import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "library.db")
APP_TITLE = "Library Management System - BBAT104 (Q02: Improve Performance)"
LOAN_DAYS = 14
FINE_PER_DAY = 2