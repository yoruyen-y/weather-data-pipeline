# Weather Data Pipeline

[![Weather pipeline](https://github.com/yoruyen-y/weather-data-pipeline/actions/workflows/weather-pipeline.yml/badge.svg)](https://github.com/yoruyen-y/weather-data-pipeline/actions/workflows/weather-pipeline.yml)

A beginner-friendly data engineering portfolio project. It collects public weather data from Open-Meteo, transforms it with Python and Polars, stores an analytics-ready Parquet file, and loads the results into PostgreSQL.

## Current progress

- [x] Fetch a small hourly weather sample from Open-Meteo with Python.
- [x] Turn the hourly JSON arrays into a typed, sorted Polars table.
- [x] Save the transformed table as a Parquet file.
- [x] Start PostgreSQL with Docker Compose and load the Parquet records in GitHub Actions.
- [x] Add SQL analysis queries and run them against PostgreSQL in GitHub Actions.

## Step 1: Fetch the data

The extraction script requests hourly temperature, precipitation, and wind speed for Istanbul. It asks for one past day and one forecast day, then saves the full API response as a timestamped JSON file in \`data/raw/\`.

\`\`\`powershell
python src\extract.py
\`\`\`

A small example response is included at [\`data/raw/sample_open_meteo_istanbul.json\`](data/raw/sample_open_meteo_istanbul.json). New timestamped downloads are kept out of Git by \`.gitignore\`.

## Step 2 and 3: Transform and save as Parquet

The transformation script reads the newest local download. If there is no download yet, it uses the checked-in sample JSON. Polars converts the hourly arrays into a typed table, adds the city coordinates, removes rows without a timestamp and duplicate city-time pairs, then sorts the result.

Create a project environment and install the Python packages:

\`\`\`powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
\`\`\`

Run the transformation:

\`\`\`powershell
.\.venv\Scripts\python.exe src\transform.py
\`\`\`

The cleaned table is saved to \`data/processed/weather_istanbul.parquet\`.

## Step 4: Load the data into PostgreSQL

Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/) on Windows. The Compose file starts PostgreSQL locally, keeps its database files in a named volume, and binds the database port to this computer only.

Copy the example settings to a local \`.env\` file, then start PostgreSQL:

\`\`\`powershell
Copy-Item .env.example .env
docker compose up -d
docker compose ps
\`\`\`

The SQL schema is created when PostgreSQL initializes its data volume for the first time. Load the Parquet rows with:

\`\`\`powershell
.\.venv\Scripts\python.exe src\load.py
\`\`\`

The loader uses an upsert keyed by city and weather time, so rerunning it updates existing hours instead of creating duplicates.

## Step 5: Analyze the weather data with SQL

The read-only queries in \`sql/analysis_queries.sql\` show:

- A daily summary with average, minimum, and maximum temperature, total precipitation, and maximum wind speed.
- The five hours with the most precipitation.
- The five hours with the strongest wind.
- Average temperature for each hour of the day in Istanbul local time.

Run all four queries against the local PostgreSQL container:

\`\`\`powershell
docker compose exec db psql -v ON_ERROR_STOP=1 -U weather_user -d weather_db -f /sql/analysis_queries.sql
\`\`\`

## GitHub Actions validation

The \`Weather pipeline\` workflow runs on pushes and pull requests to \`main\`, and can also be started manually. On a GitHub-hosted Ubuntu runner, it installs the Python dependencies, starts PostgreSQL 17 with Docker Compose, transforms the checked-in sample JSON, loads the resulting Parquet data, checks that rows were inserted, and executes all four SQL analysis queries. Each run removes its temporary PostgreSQL container and volume afterward.

## Planned data flow

\`\`\`text
Open-Meteo API → raw JSON → Polars → Parquet → PostgreSQL → SQL queries
\`\`\`

## Project structure

\`\`\`text
data/raw/        Example API response and locally generated raw downloads
data/processed/  Cleaned Parquet output
sql/             PostgreSQL schema and weather analysis queries
src/             Python extraction, transformation, and loading code
compose.yaml     Local PostgreSQL container setup
.github/         GitHub Actions workflow for the Docker pipeline
\`\`\`

## Data source and attribution

Weather data is provided by [Open-Meteo](https://open-meteo.com/) under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The included sample is an unmodified API response.
