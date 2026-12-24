"""python3 replay.py   the planned test and its side looks again, from test-pairs.csv"""
import csv
from pathlib import Path

from moves import report

rows = [{k: v if k in ("recording", "station_day") else float(v or "nan") for k, v in r.items()} for r in csv.DictReader(open(Path(__file__).parent / "test-pairs.csv"))]
report(rows)
