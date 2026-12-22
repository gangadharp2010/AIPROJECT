import unittest
from app.sql.validator import validate_and_normalize

class SqlValidatorTests(unittest.TestCase):
    def test_accepts_select_and_adds_limit(self):
        sql = validate_and_normalize("SELECT site_name FROM sites")
        self.assertIn("LIMIT 200", sql.upper())

    def test_rejects_delete(self):
        with self.assertRaises(ValueError):
            validate_and_normalize("DELETE FROM events")

    def test_rejects_data_modifying_cte(self):
        with self.assertRaises(ValueError):
            validate_and_normalize(
                "WITH removed AS (DELETE FROM events RETURNING event_id) "
                "SELECT event_id FROM removed"
            )

    def test_rejects_multiple_statements(self):
        with self.assertRaises(Exception):
            validate_and_normalize("SELECT * FROM sites; DROP TABLE sites")

    def test_rejects_unapproved_table(self):
        with self.assertRaises(ValueError):
            validate_and_normalize("SELECT * FROM pg_user")

    def test_rejects_sleep_function(self):
        with self.assertRaises(ValueError):
            validate_and_normalize("SELECT pg_sleep(5) FROM sites")

    def test_rejects_unknown_schema(self):
        with self.assertRaises(ValueError):
            validate_and_normalize("SELECT * FROM private.sites")

if __name__ == "__main__":
    unittest.main()
