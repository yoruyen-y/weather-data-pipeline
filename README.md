# Weather Data Pipeline

A beginner-friendly data engineering portfolio project that collects public weather data, transforms it with Python and Polars, stores an analytics-ready Parquet file, and loads the results into PostgreSQL.

> **Status:** Project setup. The pipeline is being built step by step.

## Project goals

- Extract weather data from the free [Open-Meteo API](https://open-meteo.com/).
- Keep a copy of the raw API response for traceability.
- Clean and transform the data with Polars.
- Save the transformed data as Parquet.
- Load records into PostgreSQL and make repeat runs safe from duplicate rows.
- Query the stored data with SQL.

## Planned data flow

```text
Open-Meteo API → Python extraction → raw JSON → Polars transformation
                                                ↓
                              Parquet file → PostgreSQL → SQL queries
```

## Planned tools

- Python
- Polars
- PostgreSQL
- Docker Compose
- Git and GitHub

## Project structure

```text
data/       Raw and processed data (generated locally)
sql/        Database schema and analysis queries
src/        Python pipeline code
```

## Build plan

1. Fetch a small weather dataset from Open-Meteo.
2. Save the raw response and inspect its fields.
3. Clean and validate the records with Polars.
4. Write the cleaned data to Parquet.
5. Start PostgreSQL with Docker and create the target table.
6. Load the data safely and add example SQL queries.
7. Document how to run the complete pipeline locally.

Setup and usage instructions will be added as each step is implemented.
