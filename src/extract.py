"""Fetch a small hourly weather sample from the Open-Meteo API."""

import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_URL = "https://api.open-meteo.com/v1/forecast"
PARAMETERS = {
    "latitude": 41.0082,
    "longitude": 28.9784,
    "hourly": "temperature_2m,precipitation,wind_speed_10m",
    "past_days": 1,
    "forecast_days": 1,
    "timezone": "Europe/Istanbul",
}


def fetch_weather() -> dict:
    """Request a small hourly sample for Istanbul and return its JSON data."""
    url = f"{API_URL}?{urlencode(PARAMETERS)}"
    request = Request(url, headers={"User-Agent": "weather-data-pipeline/0.1"})

    try:
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"Open-Meteo returned HTTP {error.code}.") from error
    except URLError as error:
        raise RuntimeError(f"Could not connect to Open-Meteo: {error.reason}") from error

    if payload.get("error"):
        raise RuntimeError(f"Open-Meteo error: {payload.get('reason', 'unknown error')}")

    hourly = payload.get("hourly")
    if not isinstance(hourly, dict) or not isinstance(hourly.get("time"), list):
        raise RuntimeError("The API response did not contain the expected hourly data.")

    return payload


def main() -> None:
    payload = fetch_weather()
    output_dir = Path(__file__).resolve().parents[1] / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = output_dir / f"open_meteo_istanbul_{timestamp}.json"

    with output_path.open("w", encoding="utf-8") as output_file:
        json.dump(payload, output_file, ensure_ascii=False, indent=2)

    record_count = len(payload["hourly"]["time"])
    print(f"Fetched {record_count} hourly records for Istanbul.")
    print(f"Raw API response saved to: {output_path}")


if __name__ == "__main__":
    main()
