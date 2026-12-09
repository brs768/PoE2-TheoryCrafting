import json
import tempfile
import unittest
from pathlib import Path
from theorycraft import connect, ingest, search

class ImportTests(unittest.TestCase):
    def test_patch_isolation_and_reimport(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.json"
            path.write_text(json.dumps([{"description": "Synthetic Impale test"}]))
            with connect(":memory:") as db:
                self.assertEqual(ingest(db, path, "test-a", "skills", "fixture"), 1)
                ingest(db, path, "test-a", "skills", "fixture")
                self.assertEqual(len(list(search(db, "test-a", "impale"))), 1)
                self.assertEqual(len(list(search(db, "test-b", "impale"))), 0)
                path.write_text("[]")
                ingest(db, path, "test-a", "skills", "fixture")
                self.assertEqual(len(list(search(db, "test-a", "impale"))), 0)

if __name__ == "__main__":
    unittest.main()
