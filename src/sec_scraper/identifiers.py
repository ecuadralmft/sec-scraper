"""ISIN / CUSIP classification and CSV ingestion."""

import csv
import re


def classify(raw: str) -> tuple[str, str]:
    """Normalize and classify an identifier as ISIN, CUSIP, or unknown."""
    v = raw.strip().upper()
    if len(v) == 12 and re.match(r"^[A-Z]{2}[A-Z0-9]{10}$", v):
        return v, "ISIN"
    if len(v) == 9 and re.match(r"^[A-Z0-9*@#]{9}$", v):
        return v, "CUSIP"
    return v, "unknown"


_HEADER_TOKENS = {"isin", "cusip", "identifier", "id"}


def read_csv(path: str) -> list[str]:
    """Read identifiers from a single-column CSV. Skips headers and blanks."""
    ids: list[str] = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            if not row or not row[0].strip():
                continue
            v = row[0].strip()
            if v.lower() in _HEADER_TOKENS:
                continue
            ids.append(v)
    return ids
