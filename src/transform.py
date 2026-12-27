"""Turn an Open-Meteo hourly JSON response into a clean Polars table."""

import json
from pathlib import Path

import polars as pl

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REQUIRED_COLUMNS = [
    "time",
    "temperature_2m",
    "precipitation",
    "wind_speed_10m",
]


def find_input_file() -> Path:
    """Use the newest local download, or the checked-in sample as a fallback."""
    downloads = sorted(RAW_DIR.glob("open_meteo_istanbul_*.json"))
    if downloads:
        return downloads[-1]

    sample_file = RAW_DIR / "sample_open_meteo_istanbul.json"
    if sample_file.exists():
        return sample_file

    raise FileNotFoundError(
        "No raw weather JSON found. Run 'python src/extract.py' first."
    )


def transform_weather(payload: dict) -> pl.DataFrame:
    """Select, type, validate, and sort the hourly weather records."""
    hourly = payload.get("hourly")
    if not isinstance(hourly, dict):
        raise ValueError("The JSON response is missing its 'hourly' object.")

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in hourly]
    if missing_columns:
        raise ValueError(f"The hourly data is missing columns: {missing_columns}")

    column_lengths = {column: len(hourly[column]) for column in REQUIRED_COLUMNS}
    if len(set(column_lengths.values())) != 1:
        raise ValueError(f"Hourly columns have different lengths: {column_lengths}")

    frame = pl.DataFrame({column: hourly[column] for column in REQUIRED_COLUMNS})

    return (
        frame.with_columns(
            pl.col("time").str.to_datetime(format="%Y-%m-%dT%H:%M", time_zone=payload["timezone"]),
            pl.col("temperature_2m").cast(pl.Float64, strict=False),
            pl.col("precipitation").cast(pl.Float64, strict=False),
            pl.col("wind_speed_10m").cast(pl.Float64, strict=False),
            pl.lit("Istanbul").alias("city"),
            pl.lit(payload["latitude"]).cast(pl.Float64).alias("latitude"),
            pl.lit(payload["longitude"]).cast(pl.Float64).alias("longitude"),
        )
        .select(
            "time",
            "city",
            "latitude",
            "longitude",
            "temperature_2m",
            "precipitation",
            "wind_speed_10m",
        )
        .drop_nulls(subset=["time"])
        .unique(subset=["city", "time"], keep="first")
        .sort(["city", "time"])
    )


def main() -> None:
    input_file = find_input_file()
    payload = json.loads(input_file.read_text(encoding="utf-8"))
    weather = transform_weather(payload)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    output_file = PROCESSED_DIR / "weather_istanbul.parquet"
    weather.write_parquet(output_file)

    print(f"Read raw data from: {input_file}")
    print(f"Cleaned rows: {weather.height}")
    print(f"Columns and data types: {weather.schema}")
    print(f"Parquet file saved to: {output_file}")
    print("First five rows:")
    print(weather.head(5).write_csv())
    print("Null counts by column:")
    print(weather.null_count().write_csv())


if __name__ == "__main__":
    main()

