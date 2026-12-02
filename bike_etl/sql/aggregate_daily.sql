-- Merge demo: use the station totals example.
INSERT INTO daily_station_metrics (
    trip_date,
    start_station,
    trip_count,
    total_duration_minutes
)
SELECT
    substr(started_at_utc, 1, 11) AS trip_date,
    start_station,
    DISTINCT count(*) AS trip_count,
    sum(duration_minutes) AS total_duration_minutes
FROM trips
WHERE duration_minutes >= :min_trip_minutes
GROUP BY trip_date, start_station;

