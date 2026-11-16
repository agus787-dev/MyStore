"""Daily external inputs: Open-Meteo reanalysis and python-holidays KR.

Source: https://open-meteo.com/en/docs/historical-weather-api (CC BY 4.0)
Source: https://holidays.readthedocs.io/ ; versions pinned in uv.lock.
The archive is modeled historical weather, not station observations.
"""
import csv
import json
from datetime import date, timedelta
from importlib.metadata import version

import holidays
import numpy as np
import openmeteo_requests

from config import ROOT, TRAIN_START, DATA_END

# Coordinates sourced from Open-Meteo geocoding, Jinju-si KR (not assumptions).
LATITUDE, LONGITUDE = 35.19278, 128.08472
VARIABLES = ("temperature_2m_max", "temperature_2m_min", "precipitation_sum", "snowfall_sum")
SECONDS_PER_DAY = 86400  # Unit conversion, not a simulation assumption.


def main():
    params = {"latitude": LATITUDE, "longitude": LONGITUDE,
              "start_date": TRAIN_START, "end_date": DATA_END,
              "daily": list(VARIABLES), "timezone": "Asia/Seoul", "models": "era5"}
    response = openmeteo_requests.Client().weather_api("https://archive-api.open-meteo.com/v1/archive", params=params)[0]
    daily = response.Daily()
    values = [daily.Variables(i).ValuesAsNumpy() for i in range(len(VARIABLES))]
    start, end = date.fromisoformat(TRAIN_START), date.fromisoformat(DATA_END)
    expected_count = (end - start).days + 1
    assert all(len(array) == expected_count and np.isfinite(array).all() for array in values)
    assert daily.Interval() == SECONDS_PER_DAY
    calendar = holidays.country_holidays("KR", years=range(start.year, end.year + 1))
    with (ROOT / "data/external_factors.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["date", "precipitation_mm", "weekday", "is_weekend", "is_holiday"], lineterminator="\n")
        writer.writeheader()
        for index in range(expected_count):
            day = start + timedelta(days=index)
            writer.writerow({"date": str(day), "precipitation_mm": float(values[2][index]),
                             "weekday": day.weekday(), "is_weekend": int(day.weekday() >= 5),
                             "is_holiday": int(day in calendar)})
    # Unused requested weather fields stay outside the model input table.
    with (ROOT / "data/weather_source.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["date", *VARIABLES])
        for index in range(expected_count):
            writer.writerow([str(start + timedelta(days=index)), *(float(array[index]) for array in values)])
    report = {"rows": expected_count, "request": params,
              "weather_source": "Open-Meteo ERA5 historical reanalysis; CC BY 4.0",
              "holiday_source": "python-holidays KR", "holidays_version": version("holidays"),
              "openmeteo_requests_version": version("openmeteo-requests"),
              "vacation": "assumed Jan-Feb and Jul-Aug; generated in env.py"}
    (ROOT / "data/external_sources.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
