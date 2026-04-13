"""Results CSV writing and console summary."""

import csv
import os


def write_results(output_dir: str, rows: list[list]) -> str:
    """Write results.csv to *output_dir*. Returns the file path."""
    path = os.path.join(output_dir, "results.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["identifier", "type", "status", "num_files", "urls"])
        w.writerows(rows)
    return path


def print_summary(total: int, counts: dict[str, int], downloaded: int, results_path: str) -> None:
    """Print a human-readable run summary to stdout."""
    print("\n=== Summary ===")
    print(f"Total identifiers: {total}")
    print(f"Found:             {counts.get('found', 0)}")
    print(f"Not found:         {counts.get('not_found', 0)}")
    print(f"Errors:            {counts.get('error', 0)}")
    print(f"Skipped (unknown): {counts.get('skipped', 0)}")
    print(f"Files downloaded:  {downloaded}")
    print(f"Results log:       {results_path}")
