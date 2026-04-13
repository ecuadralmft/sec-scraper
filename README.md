# sec-scraper

Download 424B2 pricing supplement filings (term sheets) from SEC EDGAR by ISIN or CUSIP.

## Setup

```bash
git clone <your-remote-url>
cd sec-scraper
pip install -e .
```

### Configuration

SEC EDGAR requires all programmatic access to identify the caller.

```bash
cp .env.example .env
```

Edit `.env`:

```
SEC_USER_AGENT="YourCompany you@example.com"
```

The tool will refuse to run with the placeholder value. You can also set the `SEC_USER_AGENT` environment variable directly, or pass `--user-agent` on the CLI.

## Usage

```bash
# Using the installed CLI command
sec-scraper identifiers.csv

# Or as a Python module
python -m sec_scraper identifiers.csv

# Options
sec-scraper identifiers.csv --output-dir my_downloads
sec-scraper identifiers.csv --env-file /path/to/.env
sec-scraper identifiers.csv --user-agent "MyOrg me@org.com"
```

## Input Format

A CSV file with one identifier per row. A header row is tolerated and skipped automatically.

| Type  | Format | Example |
|-------|--------|---------|
| ISIN  | 12 chars, starts with 2 letters | US0378331005 |
| CUSIP | 9 chars, alphanumeric | 037833100 |

Unrecognized identifiers are logged as `skipped`.

## Output

Downloaded filings are saved to the output directory (default: `downloads/`):

```
downloads/
  US06746PDC59.html
  78014M572.html
  results.csv
```

`results.csv` columns:

| Column | Description |
|--------|-------------|
| identifier | Input ISIN or CUSIP |
| type | ISIN, CUSIP, or unknown |
| status | found, not_found, error, or skipped |
| num_files | Number of filings downloaded |
| urls | SEC filing URL |

## Module Overview

```
src/sec_scraper/
  cli.py          — CLI entry point and pipeline orchestration
  client.py       — HTTP session, retry with backoff, rate limiting, config
  identifiers.py  — ISIN/CUSIP classification and CSV reading
  search.py       — SEC EDGAR EFTS full-text search
  downloader.py   — File download and output naming
  report.py       — Results CSV and console summary
```

## Rate Limiting

The tool uses a conservative 0.5s delay between requests (~2 req/sec), well under SEC's 10 req/sec limit. Transient errors (429, 5xx, timeouts) are retried up to 3 times with exponential backoff.

## Running Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## License

MIT
