# Weather Data Pipeline

A beginner-friendly data engineering portfolio project. It collects public weather data from Open-Meteo, transforms it with Python and Polars, stores an analytics-ready Parquet file, and loads the results into PostgreSQL.

## Current progress

- [x] Fetch a small hourly weather sample from Open-Meteo with Python.
- [x] Turn the hourly JSON arrays into a typed, sorted Polars table.
- [ ] Save the transformed data as Parquet.
- [ ] Load the data into PostgreSQL with Docker.
- [ ] Add useful SQL queries and complete the run instructions.

## Step 1: Fetch the data

The extraction script requests hourly temperature, precipitation, and wind speed for Istanbul. It asks for one past day and one forecast day, then saves the full API response as a timestamped JSON file in `data/raw/`.

```powershell
python src\extract.py
```

A small example response is included at [`data/raw/sample_open_meteo_istanbul.json`](data/raw/sample_open_meteo_istanbul.json). New timestamped downloads are kept out of Git by `.gitignore`.

## Step 2: Clean and transform the data

The transformation script reads the newest local download. If there is no download yet, it uses the checked-in sample JSON. Polars converts the parallel hourly lists into a table, parses the timestamp, casts measurements to numbers, adds the city coordinates, removes rows without a timestamp, removes duplicate city and time pairs, and sorts the result.

Create a project environment and install Polars:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the transformation and inspect the row count, column types, first five rows, and null counts:

```powershell
.\.venv\Scripts\python.exe src\transform.py
```

The transformed table is printed for now. Saving it as Parquet is the next step.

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
