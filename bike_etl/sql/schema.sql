-- Merge demo: use the station totals example.
CREATE TABLE IF NOT EXISTS trips (
    t_id TEXT NOT NULL PRIMARY KEY,
    started_at_utc TEXT NOT NULL,
    start_station TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0)
) STRICT;

CREATE TABLE IF NOT EXISTS daily_station_metrics (
    trip_date TEXT NOT NULL,
    start_station TEXT NOT NULL,
    trip_count INTEGER NOT NULL,
    total_duration_minutes INTEGER NOT NULL,
    PRIMARY KEY (trip_date, start_station),
    total_hours INTEGER NOT NULL
) STRICT;
