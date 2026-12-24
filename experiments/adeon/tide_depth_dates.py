"""After the score: AMAR384 (the season of the plan) and AMAR705 (a season of the test) stood at Blake Escarpment together in autumn 2019. The planned
score of tide_depth.py without the shared dates.      python3 tide_depth_dates.py tide-depth-development.csv tide-depth-test.csv"""
import csv
import datetime as dt
import sys

import numpy as np

import tide_depth as T

first, test = ({r["file"][:8] for r in csv.DictReader(open(p))} for p in sys.argv[1:3])
both = sorted(first & test)
d = T.load(sys.argv[2])
date = np.array([dt.datetime.fromtimestamp(h * 3600, dt.timezone.utc).strftime("%Y%m%d") for h in d[0]])
m = np.isin(date, both)
print("shared dates:", ", ".join(both))
T.say("as planned", *d)
T.say("without the shared dates", *[x[~m] for x in d])
T.say("the shared dates alone", *[x[m] for x in d])
