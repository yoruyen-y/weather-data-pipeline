# Weather Data Pipeline

A beginner-friendly data engineering portfolio project. It collects public weather data from Open-Meteo, transforms it with Python and Polars, stores an analytics-ready Parquet file, and loads the results into PostgreSQL.

## Current progress

- [x] Fetch a small hourly weather sample from Open-Meteo with Python.
- [ ] Clean and transform the records with Polars.
- [ ] Save the transformed data as Parquet.
- [ ] Load the data into PostgreSQL with Docker.
- [ ] Add useful SQL queries and complete the run instructions.

## Step 1: Fetch the data

The extraction script requests hourly temperature, precipitation, and wind speed for Istanbul. It asks for one past day and one forecast day, then saves the full API response as a timestamped JSON file in `data/raw/`.

Run it from the project root:

```bash
python src/extract.py
```

The script uses Python's standard library, so no package installation is needed for this step. A small example response is included at [`data/raw/sample_open_meteo_istanbul.json`](data/raw/sample_open_meteo_istanbul.json). New timestamped downloads are kept out of Git by `.gitignore`.

## Planned data flow

```text
Open-Meteo API → Python extraction → raw JSON → Polars transformation
                                                ↓
                              Parquet file → PostgreSQL → SQL queries
```

## Project structure

```text
data/raw/   Example API response and locally generated raw downloads
sql/        Database schema and analysis queries
src/        Python pipeline code
```

## Data source and attribution

Weather data is provided by [Open-Meteo](https://open-meteo.com/) under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). The included sample is an unmodified API response.
