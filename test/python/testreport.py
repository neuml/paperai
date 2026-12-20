"""
Report module tests
"""

import io
import unittest

from paperai.report.execute import Execute
from paperai.report.markdown import Markdown

# pylint: disable=C0411
from utils import Utils


class TestReport(unittest.TestCase):
    """
    Report tests
    """

    def testInvalid(self):
        """
        Test invalid parameters
        """

        with self.assertRaises(ValueError):
            Execute.run(Utils.PATH + "/report1.yml", 10, "invalid", Utils.PATH, None)

    def testMarkdownNonStringValues(self):
        """
        Test markdown column escaping and row writing with numeric and None values
        """

        writer = Markdown.__new__(Markdown)
        self.assertEqual(writer.column("a|b"), "a&#124;b")
        self.assertEqual(writer.column(30.0), "30.0")
        self.assertEqual(writer.column(0), "0")
        self.assertEqual(writer.column(None), "")

        output = io.StringIO()
        writer.writeRow(output, [writer.column(30.0), writer.column(None), writer.column("a|b")])
        self.assertEqual(output.getvalue(), "|30.0||a&#124;b|\n")

    def testReport1(self):
        """
        Runs test queries from report1.yml test file
        """

        # Execute report
        Execute.run(Utils.PATH + "/report1.yml", 10, "csv", Utils.PATH, None)
        Execute.run(Utils.PATH + "/report1.yml", 10, "md", Utils.PATH, None)

        counts = [
            ("Age.csv", 11),
            ("Heart Disease.csv", 5),
            ("Heart Failure.csv", 7),
            ("Report1.md", 47),
        ]

        # Check line counts
        for name, value in counts:
            self.assertEqual(Utils.linecount(Utils.PATH + "/" + name), value)

    def testReport2(self):
        """
        Runs test queries from report2.yml test file
        """

        # Execute report
        Execute.run(Utils.PATH + "/report2.yml", 10, "csv", Utils.PATH, None)
        Execute.run(Utils.PATH + "/report2.yml", 10, "md", Utils.PATH, None)

        counts = [
            ("Match.csv", 11),
            ("MatchSurround.csv", 11),
            ("Section.csv", 11),
            ("Surround.csv", 11),
            ("Report2.md", 76),
        ]

        # Check line counts
        for name, value in counts:
            self.assertEqual(Utils.linecount(Utils.PATH + "/" + name), value)

    def testReport3(self):
        """
        Runs test queries from report3.yml test file
        """

        # Execute report
        Execute.run(Utils.PATH + "/report3.yml", 1, "csv", Utils.PATH, None)
        Execute.run(Utils.PATH + "/report3.yml", 1, "md", Utils.PATH, None)
        Execute.run(Utils.PATH + "/report3.yml", 1, "ant", Utils.PATH, None, Utils.PATH)

        counts = [
            ("AI.csv", 2),
            ("All.csv", 501),
            ("Report3.md", 517),
        ]

        # Check line counts
        for name, value in counts:
            self.assertEqual(Utils.linecount(Utils.PATH + "/" + name), value)
