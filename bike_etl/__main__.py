# Merge demo: use the station totals example.
import argparse
import csv
import sqlite3
from pathlib import Path

from .pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Load a bike-share CSV files into SQLite.")
    parser.add_argument("--input", type=Path, default=Path("data/trips.csv"))
    parser.add_argument(
        "--database", type=Path, default=Path("warehouse/bike_share.sqlite3")
    )
    args = parser.parse_args()

    try:
        trips, metrics = run_pipeline(args.input, args.database)
    except (OSError, ValueError, OverflowError, csv.Error, sqlite3.Error) as error:
        parser.exit(1, f"ETL failed: {error}\n")

    print(f"Loaded {trips} trips and {metrics} daily station totals into {args.database}")


if __name__ == "__main__":
    main()
