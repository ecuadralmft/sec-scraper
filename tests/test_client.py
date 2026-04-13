"""Tests for sec_scraper.client."""

import unittest
from unittest.mock import MagicMock, patch

from sec_scraper.client import request_with_retry, load_user_agent, ConfigError

import os
import tempfile


class TestRequestWithRetry(unittest.TestCase):

    @patch("sec_scraper.client.time.sleep")
    def test_success_first_try(self, mock_sleep):
        sess = MagicMock()
        sess.request.return_value = MagicMock(status_code=200)
        resp = request_with_retry(sess, "GET", "https://example.com")
        self.assertEqual(resp.status_code, 200)
        mock_sleep.assert_not_called()

    @patch("sec_scraper.client.time.sleep")
    def test_retry_on_429(self, mock_sleep):
        r429 = MagicMock(status_code=429, headers={"Retry-After": "1"})
        r200 = MagicMock(status_code=200)
        sess = MagicMock()
        sess.request.side_effect = [r429, r200]
        resp = request_with_retry(sess, "GET", "https://example.com")
        self.assertEqual(resp.status_code, 200)
        mock_sleep.assert_called()

    @patch("sec_scraper.client.time.sleep")
    def test_retry_on_5xx(self, mock_sleep):
        r503 = MagicMock(status_code=503, headers={})
        r200 = MagicMock(status_code=200)
        sess = MagicMock()
        sess.request.side_effect = [r503, r200]
        resp = request_with_retry(sess, "GET", "https://example.com")
        self.assertEqual(resp.status_code, 200)
        mock_sleep.assert_called()


class TestLoadUserAgent(unittest.TestCase):

    def test_raises_when_missing(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigError):
                load_user_agent(env_path="/nonexistent/.env")

    def test_reads_from_env_file(self):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False)
        f.write('SEC_USER_AGENT="TestCo test@test.com"\n')
        f.close()
        try:
            with patch.dict(os.environ, {}, clear=True):
                agent = load_user_agent(env_path=f.name)
            self.assertEqual(agent, "TestCo test@test.com")
        finally:
            os.unlink(f.name)

    def test_rejects_placeholder(self):
        f = tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False)
        f.write('SEC_USER_AGENT="YourCompany you@example.com"\n')
        f.close()
        try:
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(ConfigError):
                    load_user_agent(env_path=f.name)
        finally:
            os.unlink(f.name)

    def test_env_var_takes_precedence(self):
        with patch.dict(os.environ, {"SEC_USER_AGENT": "EnvCo env@real.com"}):
            agent = load_user_agent()
        self.assertEqual(agent, "EnvCo env@real.com")


if __name__ == "__main__":
    unittest.main()
