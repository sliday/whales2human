"""Independent GC14 table check with SQL RANGE. Supply Database_BeakedWhale.csv."""
import csv
import hashlib
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

source = Path(sys.argv[1])
if hashlib.sha256(source.read_bytes()).hexdigest() != (
    "e78a4566a7f12f97a3e801694343800562102f107958142cf87ea1a2979f7dc7"
):
    raise SystemExit("Unexpected GC14 release")


def ms(s):
    t = datetime.strptime(s, "%m/%d/%Y %H:%M:%S.%f") - datetime(1970, 1, 1)
    if t.microseconds % 1000:
        raise ValueError("Expected millisecond dates")
    return t // timedelta(milliseconds=1)


db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE clicks(species TEXT, id TEXT, a INTEGER, b INTEGER)")
with source.open(newline="", encoding="utf-8") as stream:
    db.executemany("INSERT INTO clicks VALUES(?,?,?,?)", (
        (r["Species"], r["ID"], ms(r["TDet_GC01"]), ms(r["TDet_GC02"]))
        for r in csv.DictReader(stream)))
print("species, rows, IDs", db.execute(
    "SELECT species, count(*), count(DISTINCT id) FROM clicks GROUP BY species").fetchall())
for col, other in [("a", "b"), ("b", "a")]:
    db.execute(f"""CREATE TABLE links_{col} AS
        SELECT species,id,{col},count(DISTINCT {other}) AS n,count(*) AS k
        FROM clicks GROUP BY species,id,{col}""")
    db.execute(f"CREATE UNIQUE INDEX ix_{col} ON links_{col}(species,id,{col})")
    print(col, "times, multi-partner times, rows, max partners", db.execute(f"""
        SELECT count(*), sum(n>1), sum(k*(n>1)), max(n) FROM links_{col}""").fetchone())
print("rows with multiple partners on either side", db.execute("""
    SELECT count(*) FROM clicks JOIN links_a USING(species,id,a)
    JOIN links_b USING(species,id,b) WHERE links_a.n>1 OR links_b.n>1""").fetchone())
print("outside ±772/1400 seconds, no offset", db.execute(
    "SELECT count(*) FROM clicks WHERE abs(a-b)*1400 > 772000").fetchone()[0])
print("minutes, incompatible minutes, minimum incompatible rows", db.execute("""
    WITH covered AS (
        SELECT species,id,a/60000 AS minute,count(*) OVER (
            PARTITION BY species,id,a/60000 ORDER BY b-a
            RANGE BETWEEN CURRENT ROW AND 1120 FOLLOWING) AS n FROM clicks),
    loss AS (
        SELECT count(*)-max(n) AS m FROM covered GROUP BY species,id,minute)
    SELECT count(*),sum(m>0),sum(m) FROM loss""").fetchone())
