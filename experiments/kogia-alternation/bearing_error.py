"""Chosen after the score, to repeat a check that @hey-dmitri made on the pull request.

What does the detector itself say about the error of its directions, for clicks at exactly 90 degrees and for all others?

  python3 -I bearing_error.py DIR
"""
import csv, math, os, sqlite3, statistics as st, sys

root = sys.argv[1]
rows = [r for r in csv.DictReader(open(f"{root}/results/encounters_social_timing.csv")) if r["time_warning"] == "used_wav_duration"]
n, clicks, zero, below, with_zero, ratio = 0, [0, 0], [0, 0], [0, 0], 0, []
for r in rows:
    f = f"{root}/data/{r['encounter_id']}.sqlite3"
    if not os.path.exists(f) or not os.path.getsize(f):
        continue
    q = sqlite3.connect(f"file:{f}?mode=ro", uri=True).execute("select bearing0, BearingError1 from Click_Detector_Clicks").fetchall()
    n += 1
    good, had = ([], []), zero[1]
    for b, e in q:
        end = int(abs(abs(math.degrees(b)) - 90) < .01)
        clicks[end] += 1
        if e is None or e < 0:
            below[end] += 1
        elif e == 0:
            zero[end] += 1
        else:
            good[end].append(e)
    with_zero += zero[1] > had
    ratio.append(st.median(good[1]) / st.median(good[0]))
print(f"{n} recordings\n{'':34}{'elsewhere':>10}{'at 90':>8}")
print(f"{'clicks':34}{clicks[0]:10}{clicks[1]:8}\n{'error exactly 0':34}{zero[0]:10}{zero[1]:8}\n{'error missing or negative':34}{below[0]:10}{below[1]:8}")
print(f"recordings with an error of exactly 0: {with_zero}")
print(f"median error at 90 over median error elsewhere: {min(ratio):.3f} to {max(ratio):.3f}, middle {st.median(ratio):.3f}")
