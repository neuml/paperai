"""
Query module tests
"""

import sqlite3
import unittest

from contextlib import closing, redirect_stdout
from unittest.mock import Mock

from paperai.query import Query

# pylint: disable=C0411
from utils import Utils


class TestQuery(unittest.TestCase):
    """
    Query tests
    """

    def testEmpty(self):
        """
        Test empty fields.
        """

        self.assertEqual(Query.authors(None), None)
        self.assertEqual(Query.date(None), None)

    def testDateFormats(self):
        """
        Test multiple date string formats.
        """

        self.assertEqual(Query.date("2024-01-01 00:00:00"), "2024")
        self.assertEqual(Query.date("2024-05-02"), "2024-05-02")
        self.assertEqual(Query.date("2024-05-02T13:45:21Z"), "2024-05-02")
        self.assertEqual(Query.date("not-a-date"), "not-a-date")

    def testSearchSections(self):
        """Keep hit order, duplicate scores and filters when a section is missing."""
        embeddings = Mock()
        embeddings.isweighted.return_value = False
        embeddings.search.return_value = [
            {"id": 3, "score": 0.9},
            (99, 0.85),
            ("1", 0.8),
            (2, 0.75),
            (3, 0.7),
            (4, 0.65),
            (1, 0.1),
        ]

        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE sections (Id INTEGER PRIMARY KEY, Article INTEGER, Text TEXT)")
            db.executemany(
                "INSERT INTO sections VALUES (?, ?, ?)",
                [(1, 10, "Cell A"), (2, 20, "Cell B blocked"), (3, 30, "CELL C"), (4, 40, "Another section")],
            )
            results = Query.search(embeddings, db.cursor(), "+cell -blocked", 5, None)

        self.assertEqual(results, [(3, 0.9, 30, "CELL C"), ("1", 0.8, 10, "Cell A"), (3, 0.7, 30, "CELL C")])

    def testSearchBatches(self):
        """Resolve large result sets in bounded queries, preserving order across batches."""
        embeddings = Mock()
        embeddings.isweighted.return_value = False
        embeddings.search.return_value = [(i, 0.75) for i in reversed(range(1100))]

        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE sections (Id INTEGER PRIMARY KEY, Article INTEGER, Text TEXT)")
            db.executemany("INSERT INTO sections VALUES (?, ?, ?)", [(i, i, str(i)) for i in range(1100)])
            queries = []
            db.set_trace_callback(queries.append)
            results = Query.search(embeddings, db.cursor(), "cells", 220, None)

        self.assertEqual([row[0] for row in results], list(reversed(range(1100))))
        self.assertLess(len(queries), 10)

    def testRun(self):
        """
        Test query execution
        """

        # Execute query
        with open(Utils.PATH + "/query.txt", "w", newline="\n", encoding="utf-8") as query:
            with redirect_stdout(query):
                Query.run("risk factors studied", 10, Utils.PATH)

        self.assertEqual(Utils.linecount(Utils.PATH + "/query.txt"), 106)
