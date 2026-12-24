"""Independently recount paired silence-to-start transitions with SQLite."""

import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys


HERE = Path(__file__).resolve().parent
KINDS = ("reversed", "tie", "near", "beyond")
PINNED = (
    ("events.csv", "ce14d9e820470ddfec0e1639f942aa18070367e74c2f7253564c1a58010351e8"),
    ("onsets.csv", "11f05aa7c1c8a8acce55f761d69c6b32c81394462680968018abc7c382d1038e"),
)


def tick(value):
    whole, separator, fraction = value.partition(".")
    if separator and len(fraction) != 1:
        raise ValueError("Unexpected decimal precision")
    return int(value.replace(".", "")) if separator else 10 * int(whole)


def load_database():
    data = []
    for filename, digest in PINNED:
        path = HERE / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Version mismatch: {filename}")
        with path.open(encoding="utf-8", newline="") as handle:
            data.append(list(csv.DictReader(handle)))
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE marks (
            station TEXT, file TEXT, kind TEXT, mark TEXT, utc TEXT, panel TEXT,
            bearing INTEGER, clock INTEGER, duration INTEGER,
            PRIMARY KEY (station, file, kind, mark)
        );
        CREATE TABLE extensions (
            station TEXT, file TEXT, kind TEXT, mark TEXT, delta INTEGER,
            PRIMARY KEY (station, file, kind, mark)
        );
    """)
    for row in data[0]:
        stamp = next(part[:8] for part in row["file"].split(".") if len(part) >= 15 and part[8] == "T")
        day = date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:8]))
        calendar = day.isocalendar()
        if row["station"] in ("ble_amar384", "sav_amar509", "wil_amar504"):
            panel = "development"
        else:
            tested = stamp >= "20181101" or (calendar.week % 2 and calendar.weekday > 1)
            panel = "reused_test" if tested else "excluded"
        db.execute(
            "INSERT INTO marks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (row["station"], row["file"], row["kind"], row["t"], stamp, panel,
             tick(row["az"]), tick(row["t"]), tick(row["seconds"])),
        )
    db.executemany(
        "INSERT INTO extensions VALUES (?, ?, ?, ?, ?)",
        [(r["station"], r["file"], r["kind"], r["t"], tick(r["late"])) for r in data[1]],
    )
    db.executescript("""
        CREATE VIEW endpoints AS
            SELECT * FROM marks JOIN extensions USING (station, file, kind, mark);
        CREATE VIEW pairs AS
            SELECT a.station, a.file, a.utc, a.panel, a.mark AS ending, b.mark AS start,
                   b.clock - a.clock AS original, a.delta AS da, b.delta AS db,
                   a.clock + a.delta < a.duration - 1050 AS end_ok,
                   b.clock - b.delta >= 250 AS start_ok
            FROM endpoints AS a JOIN endpoints AS b USING (station, file)
            WHERE a.kind = 'end' AND b.kind = 'start' AND a.panel != 'excluded'
              AND ABS(a.bearing - b.bearing) % 3600 BETWEEN 80 AND 3520;
    """)
    assert db.execute("SELECT COUNT(*) FROM endpoints").fetchone()[0] == len(data[0]) == len(data[1])
    assert db.execute("SELECT MIN(delta) FROM extensions").fetchone()[0] >= 0
    return db


def bin_expression(expression):
    return f"""CASE WHEN {expression} < 0 THEN 'reversed' WHEN {expression} = 0 THEN 'tie'
                   WHEN {expression} < 1200 THEN 'near' ELSE 'beyond' END"""


def check(db, panel, published):
    count = db.execute("SELECT COUNT(*) FROM pairs WHERE panel = ?", (panel,)).fetchone()[0]
    assert count == published["pairs"]
    origin = bin_expression("original")
    baseline = dict(db.execute(
        f"SELECT {origin}, COUNT(*) FROM pairs WHERE panel = ? GROUP BY 1", (panel,)
    ))
    assert {kind: baseline.get(kind, 0) for kind in KINDS} == published["original"]
    for name, lag, eligible in (
        ("end_only", "original - da", "end_ok"),
        ("start_only", "original - db", "start_ok"),
        ("both", "original - da - db", "end_ok AND start_ok"),
    ):
        adjusted = bin_expression(lag)
        for field, target, kinds in (
            ("bins", adjusted, KINDS),
            ("edge_bins", f"CASE WHEN {eligible} THEN ({adjusted}) ELSE 'edge' END", KINDS + ("edge",)),
        ):
            counts = {
                (source, dest): count
                for source, dest, count in db.execute(
                    f"SELECT {origin}, {target}, COUNT(*) FROM pairs WHERE panel = ? GROUP BY 1, 2",
                    (panel,),
                )
            }
            matrix = {source: [counts.get((source, dest), 0) for dest in kinds] for source in KINDS}
            assert matrix == published[field][name], (panel, field, name)

    clear = list(db.execute("""
        SELECT station, file, utc, ending, start, da - original
        FROM pairs WHERE panel = ? AND original BETWEEN 1 AND 1199 AND end_ok
          AND da - original > 10
    """, (panel,)))
    keys = sorted([(station, file, "end", ending), (station, file, "start", start)]
                  for station, file, _, ending, start, _ in clear)
    digest = hashlib.sha256(json.dumps(keys, separators=(",", ":")).encode()).hexdigest()
    assert digest == published["clear_reversal_digest"]
    assert len(clear) == published["clear_reversals"]
    assert len({row[2] for row in clear}) == published["clear_reversal_utc_dates"]
    assert sorted(row[5] / 10 for row in clear) == published["clear_reversal_margins_s"]

    near = baseline.get("near", 0)
    moved_near, moved_pairs = db.execute("""
        SELECT SUM(original - da - db BETWEEN 1 AND 1199), COUNT(*)
        FROM pairs WHERE panel = ? AND end_ok AND start_ok
    """, (panel,)).fetchone()
    if panel == "reused_test":
        assert (near, count, moved_near, moved_pairs) == (9, 64, 8, 49)
    print(f"{panel}: original {near}/{count}, both moved {moved_near}/{moved_pairs}, "
          f"{len(clear)} clear reversals. All transitions and reversal keys verified.")


def main():
    reference = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-X", "utf8", str(HERE / "handoff_order.py")], encoding="utf-8"
    ))
    with load_database() as db:
        for panel, summary in reference.items():
            check(db, panel, summary)


if __name__ == "__main__":
    main()
