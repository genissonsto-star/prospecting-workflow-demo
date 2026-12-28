import tempfile
import unittest
from pathlib import Path
from server import Store
from domain import DomainError

class StoreTests(unittest.TestCase):
    def test_persistence_and_read(self):
        with tempfile.TemporaryDirectory() as d:
            path=str(Path(d)/"test.sqlite3")
            s=Store(path)
            before=s.read()
            self.assertEqual(Store(path).read(),before)
    def test_invalid_action_rolls_back(self):
        with tempfile.TemporaryDirectory() as d:
            s=Store(str(Path(d)/"test.sqlite3"))
            before=s.read()
            with self.assertRaises(DomainError):
                s.mutate({"type":"not-an-action"})
            self.assertEqual(s.read(),before)
