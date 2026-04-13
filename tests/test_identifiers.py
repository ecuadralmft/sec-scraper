"""Tests for sec_scraper.identifiers."""

import os
import tempfile
import unittest

from sec_scraper.identifiers import classify, read_csv


class TestClassify(unittest.TestCase):

    def test_isin(self):
        val, typ = classify("US0378331005")
        self.assertEqual(typ, "ISIN")
        self.assertEqual(val, "US0378331005")

    def test_cusip(self):
        val, typ = classify("037833100")
        self.assertEqual(typ, "CUSIP")
        self.assertEqual(val, "037833100")

    def test_unknown(self):
        _, typ = classify("NOPE")
        self.assertEqual(typ, "unknown")

    def test_whitespace_stripped(self):
        val, typ = classify("  US0378331005  \n")
        self.assertEqual(val, "US0378331005")
        self.assertEqual(typ, "ISIN")

    def test_lowercase_uppercased(self):
        val, _ = classify("us0378331005")
        self.assertEqual(val, "US0378331005")


class TestReadCsv(unittest.TestCase):

    def _tmp(self, content: str) -> str:
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, newline="")
        f.write(content)
        f.close()
        return f.name

    def test_normal_rows(self):
        p = self._tmp("US0378331005\n037833100\n")
        self.addCleanup(os.unlink, p)
        self.assertEqual(read_csv(p), ["US0378331005", "037833100"])

    def test_header_skipped(self):
        p = self._tmp("ISIN\nUS0378331005\n")
        self.addCleanup(os.unlink, p)
        self.assertEqual(read_csv(p), ["US0378331005"])

    def test_blank_rows_skipped(self):
        p = self._tmp("US0378331005\n\n  \n037833100\n")
        self.addCleanup(os.unlink, p)
        self.assertEqual(read_csv(p), ["US0378331005", "037833100"])


if __name__ == "__main__":
    unittest.main()
