"""
CSV report tests
"""

import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from paperai.report.csvr import CSV


class TestCSV(unittest.TestCase):
    """
    CSV report tests
    """

    def testCleanupClosesFile(self):
        """
        Test cleanup closes the active CSV file handle and flushes output
        """

        with tempfile.TemporaryDirectory() as tmpdir:
            db = sqlite3.connect(":memory:")
            try:
                master = os.path.join(tmpdir, "master.csv")
                with open(master, "w", encoding="utf-8") as output, patch("paperai.report.common.RAG"):
                    report = CSV(None, db, {})
                    report.query(output, "task1", "query1")
                    report.headers(["Date", "Study"], output)
                    report.writeRow(output, ["2026-01-01", "Example"])

                    handle = report.csvout
                    self.assertIsNotNone(handle)
                    self.assertFalse(handle.closed)

                report.cleanup(master)

                self.assertTrue(handle.closed)
                self.assertIsNone(report.csvout)
                self.assertFalse(os.path.exists(master))

                taskfile = os.path.join(tmpdir, "task1.csv")
                self.assertTrue(os.path.exists(taskfile))
                with open(taskfile, "r", encoding="utf-8") as f:
                    content = f.read()
                self.assertIn("Date,Study", content)
                self.assertIn("2026-01-01,Example", content)
            finally:
                db.close()
