"""Keep each run's settings and outputs without replacing older runs."""
import csv
import shutil
from datetime import datetime
from zoneinfo import ZoneInfo

from config import ROOT

SNAPSHOT_FILES = ("env.py", "config.py", "reward.py", "project_spec.md", "uv.lock",
                  "train.py", "simulate.py", "data/customer_traits.csv", "data/external_factors.csv")


def begin_run(name):
    timestamp = datetime.now(ZoneInfo("Asia/Seoul"))
    folder = ROOT / "results/runs" / f"{timestamp:%Y%m%d_%H%M%S_%f}_{name}"
    folder.mkdir(parents=True, exist_ok=False)
    for filename in SNAPSHOT_FILES:
        source = ROOT / filename
        if source.exists():
            destination = folder / "settings" / filename
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
    return folder


def finish_run(folder, run_type, success_metric, note):
    history = ROOT / "results/run_history.csv"
    exists = history.exists()
    with history.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        if not exists:
            writer.writerow(["date", "run_type", "success_metric_krw", "note", "folder"])
        writer.writerow([datetime.now(ZoneInfo("Asia/Seoul")).isoformat(), run_type,
                         success_metric, note, str(folder.relative_to(ROOT))])
