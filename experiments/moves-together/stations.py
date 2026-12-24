"""pace-stations.csv from the pace tables of #1978: season, station, recorder, hours since 1970, logarithm of the pace.

    python3 stations.py ../adeon/pace-test-ble.csv ../adeon/pace-test-other.csv ../adeon/pace-test-third.csv ../adeon/pace-development.csv ../adeon/pace-late.csv > pace-stations.csv"""
import csv
import math
import sys

SEASON = {**dict.fromkeys(("bleAMAR384", "savAMAR509", "wilAMAR504"), "2018-2019"),
          **dict.fromkeys(("bleAMAR705", "vacAMAR510", "hatAMAR378", "jaxAMAR495", "savAMAR679", "wilAMAR532", "chbAMAR706"), "2019-2020")}
rows = []
for path in sys.argv[1:]:
    for r in csv.DictReader(open(path)):
        station, recorder = r["station_day"][:-8], r["recording"].split(".")[0]
        rows.append((SEASON.get(station + recorder, "2017-2018"), station, recorder, float(r["hour"]) + 412008, math.log(float(r["pace"]))))   # 412008 h: 1970 to 2017
print("season,station,recorder,hour,log_pace")
for r in sorted(rows):
    print("%s,%s,%s,%.2f,%.4f" % r)
