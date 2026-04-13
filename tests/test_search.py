"""Tests for sec_scraper.search — fixed to match actual implementation (returns str | None)."""

import unittest
from unittest.mock import MagicMock, patch

from sec_scraper.search import search


@patch("sec_scraper.search.request_with_retry")
class TestSearch(unittest.TestCase):

    def _resp(self, body: dict) -> MagicMock:
        r = MagicMock()
        r.json.return_value = body
        return r

    def test_returns_url_on_hit(self, mock_req):
        mock_req.return_value = self._resp({"hits": {"hits": [
            {
                "_source": {"adsh": "00-11-22", "ciks": ["789"], "file_date": "2024-01-01"},
                "_id": "00-11-22:doc.htm",
            }
        ]}})
        url = search(MagicMock(), "037833100")
        self.assertEqual(url, "https://www.sec.gov/Archives/edgar/data/789/001122/doc.htm")

    def test_returns_none_on_empty(self, mock_req):
        mock_req.return_value = self._resp({"hits": {"hits": []}})
        self.assertIsNone(search(MagicMock(), "NOTHING"))

    def test_picks_most_recent(self, mock_req):
        mock_req.return_value = self._resp({"hits": {"hits": [
            {"_source": {"adsh": "00-00-01", "ciks": ["1"], "file_date": "2023-01-01"}, "_id": "00-00-01:old.htm"},
            {"_source": {"adsh": "00-00-02", "ciks": ["1"], "file_date": "2024-06-01"}, "_id": "00-00-02:new.htm"},
        ]}})
        url = search(MagicMock(), "TEST12345")
        self.assertIn("new.htm", url)


if __name__ == "__main__":
    unittest.main()
