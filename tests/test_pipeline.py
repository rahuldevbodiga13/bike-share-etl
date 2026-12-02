# Merge demo: use the station totals example.
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from bike_etl import settings
from bike_etl.pipeline import run_pipeline


class PipelineTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.input_csv = self.root / "trips.csv"
        self.database = self.root / "warehouse" / "bike_share.sqlite3"

    def write_trips(self, *rows):
        header = "trip_id,started_at,start_station,duration_minutes\n"
        self.input_csv.write_text(header + "\n".join(rows) + "\n", encoding="utf-8")

    def query(self, sql):
        with closing(sqlite3.connect(self.database)) as connection:
            return connection.execute(sql).fetchall()

    def metrics(self):
        return self.query(
            "SELECT * FROM daily_station_metrics ORDER BY trip_date, start_station"
        )

    def test_aggregates_by_utc_date_and_station(self):
        self.write_trips(
            "A,2025-06-01T19:00:00-07:00,Waterfront,15",
            "B,2025-06-02T10:00:00Z,Waterfront,20",
            "C,2025-06-02T12:00:00Z,Science World,12",
        )

        self.assertEqual(run_pipeline(self.input_csv, self.database), (3, 2))
        self.assertEqual(
            self.metrics(),
            [("2025-06-02", "Science World", 1, 12), ("2025-06-02", "Waterfront", 2, 35)],
        )
        self.assertEqual(
            self.query("SELECT started_at_utc FROM trips WHERE trip_id = 'A'"),
            [("2025-06-02T02:00:00+00:00",)],
        )

    def test_threshold_is_inclusive_and_only_filters_metrics(self):
        self.write_trips(
            "A,2025-06-01T09:00:00Z,Waterfront,4",
            "B,2025-06-01T10:00:00Z,Waterfront,5",
        )
        with patch.object(settings, "MIN_TRIP_MINUTES", 5):
            self.assertEqual(run_pipeline(self.input_csv, self.database), (2, 1))

        self.assertEqual(self.metrics(), [("2025-06-01", "Waterfront", 1, 5)])

    def test_reruns_replace_the_snapshot(self):
        self.write_trips("A,2025-06-01T09:00:00Z,Waterfront,15")
        for _ in range(2):
            self.assertEqual(run_pipeline(self.input_csv, self.database), (1, 1))
        self.assertEqual(self.metrics(), [("2025-06-01", "Waterfront", 1, 15)])

        self.write_trips("B,2025-06-02T09:00:00Z,Science World,20")
        self.assertEqual(run_pipeline(self.input_csv, self.database), (1, 1))
        self.assertEqual(self.query("SELECT trip_id FROM trips"), [("B",)])
        self.assertEqual(self.metrics(), [("2025-06-02", "Science World", 1, 20)])

    def test_duplicate_trip_rolls_back_both_tables(self):
        self.write_trips("A,2025-06-01T09:00:00Z,Waterfront,15")
        run_pipeline(self.input_csv, self.database)

        self.write_trips(
            "B,2025-06-02T09:00:00Z,Science World,20",
            "B,2025-06-02T10:00:00Z,Science World,20",
        )
        with self.assertRaises(sqlite3.IntegrityError):
            run_pipeline(self.input_csv, self.database)

        self.assertEqual(self.query("SELECT trip_id FROM trips"), [("A",)])
        self.assertEqual(self.metrics(), [("2025-06-01", "Waterfront", 1, 15)])

    def test_timestamp_requires_a_timezone(self):
        self.write_trips("A,2025-06-01T09:00:00,Waterfront,15")
        with self.assertRaisesRegex(ValueError, "time zone offset"):
            run_pipeline(self.input_csv, self.database)

    def test_duration_must_be_positive(self):
        self.write_trips("A,2025-06-01T09:00:00Z,Waterfront,0")
        with self.assertRaisesRegex(ValueError, "duration_minutes must be positive"):
            run_pipeline(self.input_csv, self.database)
