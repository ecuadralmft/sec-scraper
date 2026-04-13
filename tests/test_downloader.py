"""Tests for sec_scraper.downloader."""

import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from sec_scraper.downloader import download_file, output_path


class TestOutputPath(unittest.TestCase):

    def test_format(self):
        self.assertEqual(output_path("/tmp/out", "ABC123456"), "/tmp/out/ABC123456.html")


class TestDownloadFile(unittest.TestCase):

    @patch("sec_scraper.downloader.request_with_retry")
    def test_writes_content(self, mock_req):
        resp = MagicMock(status_code=200, content=b"<html>test</html>")
        mock_req.return_value = resp
        with tempfile.TemporaryDirectory() as d:
            dest = os.path.join(d, "test.html")
            download_file(MagicMock(), "https://example.com/doc.htm", dest)
            with open(dest, "rb") as f:
                self.assertEqual(f.read(), b"<html>test</html>")


if __name__ == "__main__":
    unittest.main()
