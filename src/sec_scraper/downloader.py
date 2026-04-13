"""File download and output naming."""

import os

import requests

from sec_scraper.client import request_with_retry


def download_file(session: requests.Session, url: str, dest: str) -> None:
    """Download *url* and write contents to *dest*."""
    resp = request_with_retry(session, "GET", url)
    resp.raise_for_status()
    with open(dest, "wb") as f:
        f.write(resp.content)


def output_path(output_dir: str, identifier: str) -> str:
    """Return the destination file path for a given identifier."""
    return os.path.join(output_dir, f"{identifier}.html")
