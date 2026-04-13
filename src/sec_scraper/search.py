"""SEC EDGAR EFTS search for 424B2 filings."""

import requests

from sec_scraper.client import request_with_retry

EFTS_URL = "https://efts.sec.gov/LATEST/search-index"


def search(session: requests.Session, identifier: str) -> str | None:
    """Query EFTS for a 424B2 filing matching *identifier*.

    Returns the filing URL for the most recent match, or None if no hits.
    """
    resp = request_with_retry(
        session, "GET", EFTS_URL,
        params={"q": f'"{identifier}"', "forms": "424B2"},
    )
    resp.raise_for_status()
    hits = resp.json().get("hits", {}).get("hits", [])
    if not hits:
        return None
    best = max(hits, key=lambda h: h.get("_source", {}).get("file_date", ""))
    src = best.get("_source", {})
    parts = best.get("_id", "").split(":", 1)
    adsh = src.get("adsh", parts[0] if parts else "")
    filename = parts[1] if len(parts) > 1 else ""
    cik = (src.get("ciks") or [""])[0]
    if adsh and filename and cik:
        return f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{filename}"
    return None
