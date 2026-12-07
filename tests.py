"""Basic normal and boundary tests for the expense-cleaning functions."""
import unittest
import pandas as pd
from main import clean_expenses, analyse

class ExpenseCleaningTests(unittest.TestCase):
    def test_removes_duplicate_and_invalid_rows(self):
        sample = pd.DataFrame([
            ["2026-02-01", "Food", 100, "Lunch"],
            ["2026-02-01", "Food", 100, "Lunch"],  # duplicate
            ["2026-02-02", "Travel", None, "Missing amount"],
            ["2026-02-03", "Food", -5, "Negative amount"],
        ], columns=["date", "category", "amount", "description"])
        result = clean_expenses(sample)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["amount"], 100)

    def test_empty_input_is_cleaned_to_empty(self):
        sample = pd.DataFrame(columns=["date", "category", "amount", "description"])
        result = clean_expenses(sample)
        self.assertTrue(result.empty)

    def test_missing_required_column_raises_error(self):
        with self.assertRaises(ValueError):
            clean_expenses(pd.DataFrame({"date": ["2026-02-01"]}))

    def test_analysis_rejects_empty_data(self):
        empty = pd.DataFrame(columns=["date", "category", "amount", "description"])
        with self.assertRaises(ValueError):
            analyse(empty)

if __name__ == "__main__":
    unittest.main(verbosity=2)
