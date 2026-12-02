<!-- Merge demo: use the station totals example. -->
# Bike Share ETL

This batch pipeline loads a fictional bike-share CSV into SQLite and summarizes trips by UTC date and starting station. It runs with Python 3.12 or Docker Compose. The included data is ready to use offline with Python.

| File or folder | Purpose |
| --- | --- |
| `data/trips.csv` | Eight sample trips with time zone offsets |
| `bike_etl/extract.py` | Read and validate the CSV and normalize timestamps to UTC |
| `bike_etl/pipeline.py` | Load the trips and refresh the metrics in a single transaction |
| `bike_etl/sql/` | SQLite table definitions and aggregation query |
| `bike_etl/settings.py` | Minimum trip duration for station metrics |
| `tests/` | Pipeline tests for aggregation, validation, reruns, and rollback |
| `.github/workflows/ci.yml` | Run tests and the Docker job on pushes and PRs targeting `main` |

The `trips` table holds all validated trips. The `daily_station_metrics` table counts qualifying trips and sums their duration. Each successful run replaces the previous snapshot. If loading or aggregation fails, SQLite rolls back both tables.

## Run locally

Run these commands from the repo root with Python 3.12 or later. On Windows, use `py -3.12` if that is how you launch Python.

```sh
python -m bike_etl
python -m sqlite3 warehouse/bike_share.sqlite3 "SELECT * FROM daily_station_metrics ORDER BY trip_date, start_station"
python -m unittest discover -s tests -v
```

The sample should load **8 trips** and produce **4 daily station totals**. For example, Waterfront has 2 qualifying trips totaling 25 minutes on June 1, 2025, UTC. To use your own CSV, pass `--input path/to/trips.csv` and keep the sample file's header order. Use unique trip IDs, ISO 8601 timestamps with offsets, station names, and positive whole minutes. Use `--database path/to/output.sqlite3` to set the output file.

## Run with Docker Compose

```sh
docker compose run --rm --build etl
docker compose run --rm --entrypoint python etl -m sqlite3 /data/bike_share.sqlite3 "SELECT * FROM daily_station_metrics ORDER BY trip_date, start_station"
```

Compose stores the database in the `warehouse` named volume, so a second container can query the same database.

## Push to GitHub

The ZIP contains a Git repository with one starter commit on `main`. Extract the ZIP, open the `bike-share-etl` directory in a terminal, and create an empty GitHub repository. Replace `YOUR-USERNAME` in the example URL.

```sh
git status
git remote add origin https://github.com/YOUR-USERNAME/bike-share-etl.git
git push -u origin main
```

## Demo a pull request and merge conflict

### Open two pull requests

Start the first branch from `main`.

```sh
git switch main
git switch -c demo/min-trip-5
```

In `bike_etl/settings.py`, change `MIN_TRIP_MINUTES` from `1` to `5`. Commit and push it, then open a GitHub pull request targeting `main`.

```sh
git add bike_etl/settings.py
git commit -m "Count trips of at least five minutes"
git push -u origin HEAD
```

Start the second branch from the same `main` commit.

```sh
git switch main
git switch -c demo/min-trip-10
```

Change the same line from `1` to `10`. Commit and push it, then open a second pull request targeting `main`.

```sh
git add bike_etl/settings.py
git commit -m "Count trips of at least ten minutes"
git push -u origin HEAD
```

### Trigger and resolve the conflict

Merge the first PR on GitHub, then refresh the second PR. GitHub reports a conflict because the two branches changed the same line. You can resolve it in GitHub's editor or follow the local steps below.

For the local resolution, fetch and merge the updated base branch into the second feature branch.

```sh
git fetch origin
git switch demo/min-trip-10
git merge origin/main
```

Open `bike_etl/settings.py`, remove the conflict markers, and keep one assignment, for example `MIN_TRIP_MINUTES = 10`. Then finish the merge.

```sh
python -m unittest discover -s tests -v
git add bike_etl/settings.py
git commit -m "Resolve minimum trip duration conflict"
git push
```

You can see the effect by querying the warehouse again after a fresh run. For example, the June 1 Waterfront total goes from 25 to 18 minutes when the threshold changes from 1 to 10.
