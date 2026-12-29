# Weather Data Pipeline

[![Weather pipeline](https://github.com/yoruyen-y/weather-data-pipeline/actions/workflows/weather-pipeline.yml/badge.svg)](https://github.com/yoruyen-y/weather-data-pipeline/actions/workflows/weather-pipeline.yml)

A beginner-friendly data engineering portfolio project. It collects public weather data from Open-Meteo, transforms it with Python and Polars, stores an analytics-ready Parquet file, and loads the results into PostgreSQL.

## Current progress

- [x] Fetch a small hourly weather sample from Open-Meteo with Python.
- [x] Turn the hourly JSON arrays into a typed, sorted Polars table.
- [x] Save the transformed table as a Parquet file.
- [x] Start PostgreSQL with Docker Compose and load the Parquet records in GitHub Actions.
- [ ] Add useful SQL queries and complete the run instructions.

## Step 1: Fetch the data

The extraction script requests hourly temperature, precipitation, and wind speed for Istanbul. It asks for one past day and one forecast day, then saves the full API response as a timestamped JSON file in `data/raw/`.

```powershell
python src\extract.py
```

A small example response is included at [`data/raw/sample_open_meteo_istanbul.json`](data/raw/sample_open_meteo_istanbul.json). New timestamped downloads are kept out of Git by `.gitignore`.

## Step 2 and 3: Transform and save as Parquet

The transformation script reads the newest local download. If there is no download yet, it uses the checked-in sample JSON. Polars converts the hourly arrays into a typed table, adds the city coordinates, removes rows without a timestamp and duplicate city-time pairs, then sorts the result.

Create a project environment and install the Python packages:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the transformation:

```powershell
.\.venv\Scripts\python.exe src\transform.py
```

The cleaned table is saved to `data/processed/weather_istanbul.parquet`.

## Step 4: Load the data into PostgreSQL

Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/) on Windows. The Compose file starts PostgreSQL locally, keeps its database files in a named volume, and binds the database port to this computer only.

Copy the example settings to a local `.env` file, then start PostgreSQL:

```powershell
Copy-Item .env.example .env
docker compose up -d
docker compose ps
```

The SQL schema is created when PostgreSQL initializes its data volume for the first time. Load the Parquet rows with:

```powershell
.\.venv\Scripts\python.exe src\load.py
```

The loader uses an upsert keyed by city and weather time, so rerunning it updates existing hours instead of creating duplicates. To inspect the loaded data:

```powershell
docker compose exec db psql -U weather_user -d weather_db -c "SELECT city, COUNT(*) AS row_count, MIN(weather_time) AS first_hour, MAX(weather_time) AS last_hour FROM weather_hourly GROUP BY city;"
```

## GitHub Actions validation

The `Weather pipeline` workflow runs on pushes and pull requests to `main`, and can also be started manually. On a GitHub-hosted Ubuntu runner, it installs the Python dependencies, starts PostgreSQL 17 with Docker Compose, transforms the checked-in sample JSON, loads the resulting Parquet data, and verifies that PostgreSQL contains rows. The first run completed successfully and loaded 48 rows. The database container and its temporary volume are removed at the end of each run.

## Planned data flow

```text
Open-Meteo API → raw JSON → Polars → Parquet → PostgreSQL → SQL queries
```

## Project structure

```text
data/raw/        Example API response and locally generated raw downloads
data/processed/  Cleaned Parquet output
sql/             PostgreSQL table schema and later analysis queries
src/             Python extraction, transformation, and loading code
compose.yaml     Local PostgreSQL container setup
.github/         GitHub Actions workflow for the Docker pipeline
```

## Data source and attribution

Weather data is provided by [Open-Meteo](https://open-meteo.com/) under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The included sample is an unmodified API response.
