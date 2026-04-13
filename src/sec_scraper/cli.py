"""CLI entry point for sec-scraper."""

import argparse
import os

from sec_scraper.client import create_session, throttle
from sec_scraper.downloader import download_file, output_path
from sec_scraper.identifiers import classify, read_csv
from sec_scraper.report import print_summary, write_results
from sec_scraper.search import search


def main() -> None:
    ap = argparse.ArgumentParser(description="Download 424B2 term sheets from SEC EDGAR by ISIN/CUSIP")
    ap.add_argument("csv_path", help="CSV file with identifiers (one per row)")
    ap.add_argument("--output-dir", default="downloads", help="Output directory (default: downloads)")
    ap.add_argument("--user-agent", default=None, help="Override SEC_USER_AGENT from .env")
    ap.add_argument("--env-file", default=None, help="Path to .env file (default: .env in cwd)")
    args = ap.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    sess = create_session(user_agent=args.user_agent, env_path=args.env_file)

    identifiers = read_csv(args.csv_path)
    print(f"Loaded {len(identifiers)} identifiers from {args.csv_path}\n")

    results: list[list] = []
    total_dl = 0
    counts: dict[str, int] = {"found": 0, "not_found": 0, "error": 0, "skipped": 0}

    for raw in identifiers:
        ident, id_type = classify(raw)
        print(f"[{id_type:>7}] {ident}", end=" ")

        if id_type == "unknown":
            print("— skipped")
            results.append([ident, id_type, "skipped", 0, ""])
            counts["skipped"] += 1
            continue

        try:
            url = search(sess, ident)
            throttle()
        except Exception as e:
            print(f"— search error: {e}")
            results.append([ident, id_type, "error", 0, str(e)])
            counts["error"] += 1
            continue

        if not url:
            print("— not found")
            results.append([ident, id_type, "not_found", 0, ""])
            counts["not_found"] += 1
            continue

        dest = output_path(args.output_dir, ident)
        try:
            download_file(sess, url, dest)
            print(f"— ✓ {dest}")
            total_dl += 1
            counts["found"] += 1
            results.append([ident, id_type, "found", 1, url])
            throttle()
        except Exception as e:
            print(f"— download error: {e}")
            counts["error"] += 1
            results.append([ident, id_type, "error", 0, url])

    rpath = write_results(args.output_dir, results)
    print_summary(len(identifiers), counts, total_dl, rpath)


if __name__ == "__main__":
    main()
