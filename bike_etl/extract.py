# Merge demo: use the station totals example.
import csv
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path

CSV_HEADER = ["new_id", "trip_id", "started_at", "start_station", "duration_minutes"]


def read_trips(path: Path) -> Iterator[tuple[str, str, str, int]]:
    """Yield validated CSV records with start times normalized to UTC."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        if next(rows, None) != CSV_HEADER:
            raise ValueError(f"{path}: expected header {','.join(CSV_HEADER)}")

        for row in rows:
            if not row:
                continue
            if len(row) != len(CSV_HEADER):
                raise ValueError(f"{path}:{rows.line_num}: expected four fields")

            trip_id, started_at, station, duration = (field.strip() for field in row)
            try:
                if not trip_id or not station:
                    raise ValueError("trip_id and start_station are required")

                timestamp = datetime.fromisoformat(started_at)
                if timestamp.utcoffset() is None:
                    raise ValueError("started_at must include a time zone offset")

                minutes = int(duration)
                if minutes <= 0:
                    raise ValueError("duration_minutes must be positive")

                utc_timestamp = timestamp.astimezone(timezone.utc).isoformat()
            except (ValueError, OverflowError) as error:
                raise ValueError(f"{path}:{rows.line_num}: {error}") from error

            yield trip_id, utc_timestamp, station, minutes
