# sec-scraper

A command-line tool that downloads 424B2 pricing supplement filings (structured product term sheets) from [SEC EDGAR](https://www.sec.gov/edgar/searchedgar/companysearch) using ISIN or CUSIP identifiers.

## Table of Contents

- [Overview](#overview)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Input Format](#input-format)
- [Output](#output)
- [Architecture](#architecture)
- [Rate Limiting & Retry](#rate-limiting--retry)
- [Running Tests](#running-tests)
- [Contributing](#contributing)
- [License](#license)

## Overview

Structured product term sheets are filed with the SEC as [Form 424B2](https://www.sec.gov/forms). Given a list of product identifiers (ISINs or CUSIPs), this tool automatically searches the SEC EDGAR full-text search (EFTS) API and downloads the corresponding filing documents — eliminating the need to manually request them from each issuer.

## Requirements

- Python 3.10 or higher
- A valid SEC EDGAR user-agent identity (see [Configuration](#configuration))

## Installation

```bash
git clone https://github.com/ecuadralmft/sec-scraper.git
cd sec-scraper
pip install -e .
```

This installs the `sec-scraper` CLI command.

## Configuration

SEC EDGAR requires all programmatic access to include a `User-Agent` header identifying your organization and a contact email. See [SEC's access policy](https://www.sec.gov/os/accessing-edgar-data).

1. Copy the example config:

   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your identity:

   ```
   SEC_USER_AGENT="YourCompany you@yourdomain.com"
   ```

The tool will **refuse to run** if:
- No `.env` file or `SEC_USER_AGENT` environment variable is found
- The value still contains the placeholder `example.com`

You can also set the environment variable directly:

```bash
export SEC_USER_AGENT="YourCompany you@yourdomain.com"
```

Or pass it as a CLI flag (overrides all other sources):

```bash
sec-scraper identifiers.csv --user-agent "YourCompany you@yourdomain.com"
```

**Resolution order:** `--user-agent` flag → `SEC_USER_AGENT` env var → `.env` file

## Usage

```bash
# Basic usage
sec-scraper identifiers.csv

# Specify output directory
sec-scraper identifiers.csv --output-dir my_downloads

# Point to a specific .env file
sec-scraper identifiers.csv --env-file /path/to/.env

# Override user-agent directly
sec-scraper identifiers.csv --user-agent "YourCompany you@yourdomain.com"

# Run as a Python module (alternative)
python -m sec_scraper identifiers.csv
```

### CLI Reference

| Argument | Required | Default | Description |
|---|---|---|---|
| `csv_path` | Yes | — | CSV file with one ISIN or CUSIP per row |
| `--output-dir` | No | `downloads` | Directory for downloaded filings and results log |
| `--user-agent` | No | — | Override SEC_USER_AGENT from config |
| `--env-file` | No | `.env` (cwd) | Path to .env configuration file |

## Input Format

A single-column CSV file with one identifier per row. A header row is tolerated and automatically skipped.

```csv
US06746PDC59
US06746PDB76
78014M572
61766YCK5
```

### Supported Identifier Types

| Type | Format | Example |
|------|--------|---------|
| ISIN | 12 characters, starts with 2 uppercase letters (ISO 6166) | `US0378331005` |
| CUSIP | 9 characters, alphanumeric (may include `*`, `@`, `#`) | `037833100` |

- Mixed identifier types in the same file are supported
- Leading/trailing whitespace is stripped automatically
- Identifiers matching neither pattern are logged as `skipped` and ignored

## Output

### Downloaded Files

Saved to the output directory as `<IDENTIFIER>.html`:

```
downloads/
  US06746PDC59.html
  78014M572.html
  results.csv
```

### Results Log

`results.csv` is written to the output directory after every run:

| Column | Description |
|--------|-------------|
| `identifier` | The ISIN or CUSIP as read from input |
| `type` | `ISIN`, `CUSIP`, or `unknown` |
| `status` | `found`, `not_found`, `error`, or `skipped` |
| `num_files` | Count of filings downloaded for this identifier |
| `urls` | SEC filing URL |

### Console Summary

```
=== Summary ===
Total identifiers: 25
Found:             18
Not found:          5
Errors:             1
Skipped (unknown):  1
Files downloaded:  18
Results log:       downloads/results.csv
```

## Architecture

```
src/sec_scraper/
├── cli.py            — CLI entry point and pipeline orchestration
├── client.py         — HTTP session, retry with backoff, rate limiting, .env config
├── identifiers.py    — ISIN/CUSIP classification and CSV reading
├── search.py         — SEC EDGAR EFTS full-text search + URL construction
├── downloader.py     — File download and output naming
└── report.py         — Results CSV generation and console summary
```

### Data Flow

```
CSV file → identifiers.py (parse + classify)
         → search.py (query EFTS API per identifier)
         → downloader.py (fetch filing HTML)
         → report.py (write results.csv + print summary)
```

### SEC EDGAR EFTS API

The tool queries the public full-text search endpoint:

```
GET https://efts.sec.gov/LATEST/search-index?q="<IDENTIFIER>"&forms=424B2
```

No API key is required. Only the `User-Agent` header is mandatory.

## Rate Limiting & Retry

| Setting | Value | Notes |
|---------|-------|-------|
| Request delay | 0.5s between requests | ~2 req/sec, well under SEC's 10 req/sec limit |
| Max retries | 3 per request | On transient failures only |
| Backoff | Exponential (2s → 4s → 8s) | On HTTP 429, 5xx, connection errors, timeouts |
| Timeout | 30s per request | Connection + read timeout |

On HTTP 429 responses, the `Retry-After` header is respected if present.

After all retries are exhausted for a given identifier, the error is logged and the tool continues to the next identifier.

**"Not found" is expected.** Many identifiers may not have a corresponding 424B2 filing on EDGAR. These are logged as `not_found` — not treated as errors.

## Running Tests

```bash
cd sec-scraper
PYTHONPATH=src python -m unittest discover -s tests -v
```

Test coverage by module:

| Test File | Covers | Tests |
|-----------|--------|-------|
| `test_identifiers.py` | ISIN/CUSIP classification, CSV parsing | 8 |
| `test_client.py` | Retry logic, config loading, placeholder rejection | 7 |
| `test_search.py` | URL construction, empty results, recency selection | 3 |
| `test_downloader.py` | Output path formatting, file writing | 2 |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. Run the test suite to verify nothing is broken
5. Commit and push
6. Open a pull request

## License

MIT
