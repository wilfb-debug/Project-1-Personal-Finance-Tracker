import tempfile
import unittest
from pathlib import Path

from main import calculate_balance, filter_transactions, get_category_totals
from storage import load_transactions, save_transactions


class TestFinanceTracker(unittest.TestCase):
    def setUp(self):
        # Sample data used across tests
        self.sample_tx = [
            {"amount": 2000.0, "category": "Salary", "type": "income", "date": "01-11-2026"},
            {"amount": 250.0, "category": "Food", "type": "expense", "date": "05-11-2026"},
            {"amount": 100.0, "category": "Food", "type": "expense", "date": "10-12-2026"},
        ]

    # Test 1: Check net balance math
    def test_calculate_balance(self):
        result = calculate_balance(self.sample_tx)
        self.assertEqual(result, 1650.0)

    # Test 2: Check month and category filtering
    def test_filter_transactions(self):
        nov_tx = filter_transactions(self.sample_tx, month="11-2026")
        self.assertEqual(len(nov_tx), 2)

        food_tx = filter_transactions(self.sample_tx, category="food")
        self.assertEqual(len(food_tx), 2)

    # Test 3: Check saving and loading with storage.py
    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            test_file = Path(tmp_dir) / "test_transactions.json"
            save_transactions(self.sample_tx, file_path=test_file)
            loaded = load_transactions(file_path=test_file)
            self.assertEqual(loaded, self.sample_tx)


if __name__ == "__main__":
    unittest.main()