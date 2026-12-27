"""Load the cleaned weather Parquet file into PostgreSQL."""

import os
from pathlib import Path

import polars as pl
import psycopg
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PARQUET_FILE = PROJECT_ROOT / "data" / "processed" / "weather_istanbul.parquet"

UPSERT_SQL = """
INSERT INTO weather_hourly (
    weather_time,
    city,
    latitude,
    longitude,
    temperature_2m,
    precipitation,
    wind_speed_10m
)
VALUES (%s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (city, weather_time) DO UPDATE SET
    latitude = EXCLUDED.latitude,
    longitude = EXCLUDED.longitude,
    temperature_2m = EXCLUDED.temperature_2m,
    precipitation = EXCLUDED.precipitation,
    wind_speed_10m = EXCLUDED.wind_speed_10m;
"""


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")

    if not PARQUET_FILE.exists():
        raise FileNotFoundError(
            "Parquet file not found. Run 'python src/transform.py' first."
        )

    weather = pl.read_parquet(PARQUET_FILE)
    required_columns = {
        "time",
        "city",
        "latitude",
        "longitude",
        "temperature_2m",
        "precipitation",
        "wind_speed_10m",
    }
    missing_columns = required_columns.difference(weather.columns)
    if missing_columns:
        raise ValueError(f"Parquet file is missing columns: {sorted(missing_columns)}")

    rows = [
        (
            row["time"],
            row["city"],
            row["latitude"],
            row["longitude"],
            row["temperature_2m"],
            row["precipitation"],
            row["wind_speed_10m"],
        )
        for row in weather.iter_rows(named=True)
    ]

    connection_settings = {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "dbname": os.getenv("POSTGRES_DB", "weather_db"),
        "user": os.getenv("POSTGRES_USER", "weather_user"),
        "password": os.getenv(
            "POSTGRES_PASSWORD", "weather_local_dev_password"
        ),
    }

    try:
        with psycopg.connect(**connection_settings) as connection:
            with connection.cursor() as cursor:
                cursor.executemany(UPSERT_SQL, rows)
    except psycopg.OperationalError as error:
        raise SystemExit(
            "Could not connect to PostgreSQL. Start Docker and run 'docker compose up -d'."
        ) from error

    print(f"Inserted or updated {len(rows)} weather rows in PostgreSQL.")


if __name__ == "__main__":
    main()
