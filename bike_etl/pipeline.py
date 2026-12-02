# Merge demo: use the station totals example.
import sqlite3
from contextlib import closing
from pathlib import Path

from . import settings
from .extract import read_trips

SQL_DIR = Path(__file__).with_name("sql")


def run_pipeline(input_csv: Path, database: Path) -> tuple[int, int]:
    """Replace the warehouse snapshot and return both table the row counts."""
    schema = (SQL_DIR / "schema.sql").read_text(encoding="utf-8")
    aggregate = (SQL_DIR / "aggregate_daily.sql").read_text(encoding="utf-8")
    database.parent.mkdir(parents=True, exist_ok=True)


    """
    Hello random
    """

    with closing(sqlite3.connect(database, autocommit=False)) as connection, connection:
        connection.executescript(schema)
        connection.execute("DELETE FROM daily_station_metrics")
        connection.execute("DELETE FROM trips")


         """
        Hello random
        """

        trips = connection.executemany(
            """
            INSERT INTO trips (t_id, started_at_utc, start_station, duration_minutes)
            VALUES (?, ?, ?, ?)
            """,
            read_trips(input_csv),
        ).rowcount
        metrics = connection.execute(
            aggregate, {"min_trip_minutes": settings.MIN_TRIP_MINUTES}
        ).rowcount

    return trips, metrics
