import unittest
from utils.validators import valid_isbn, valid_phone, valid_email, valid_copies


class TestValidators(unittest.TestCase):
    def test_isbn_ok(self):
        self.assertEqual(valid_isbn("978-0-13-235088-4"), "9780132350884")

    def test_isbn_bad(self):
        with self.assertRaises(ValueError):
            valid_isbn("1234")

    def test_phone(self):
        self.assertEqual(valid_phone("9876543210"), "9876543210")
        with self.assertRaises(ValueError):
            valid_phone("98765")

    def test_email(self):
        with self.assertRaises(ValueError):
            valid_email("not-an-email")

    def test_copies(self):
        with self.assertRaises(ValueError):
            valid_copies("0")


if __name__ == "__main__":
    unittest.main()