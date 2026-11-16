"""Confirmed run settings; dates and seed are simulation assumptions."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEED = 42  # User-confirmed reproducibility assumption.
PERSONA_COUNT = 100  # User-requested sample size.
MIN_AGE, MAX_AGE = 19, 35  # User-confirmed selection assumptions.
EPISODE_DAYS = 90  # Confirmed simulation assumption.
TRAIN_START, TRAIN_END = "2016-01-01", "2024-12-31"
EVALUATION_STARTS = ("2025-01-01", "2025-04-01", "2025-07-01", "2025-10-01")
DATA_END = "2025-12-31"
RAIN_MM = 1.0  # Confirmed assumed rainy-day threshold.
VACATION_MONTHS = (1, 2, 7, 8)  # Confirmed assumed university vacations.
OPEN_HOUR, CLOSE_HOUR = 10, 22  # User-confirmed opening hours.
