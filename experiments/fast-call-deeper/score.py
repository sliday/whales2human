"""score.py S04_DIR OUT.csv [dev]: every wearer coda of the May 2018 tag clips, then clips, trips and the verdict.

With dev it reads only the eight clips without caller labels, taking the codas at least half as loud as the loudest.
"""
import csv
import glob
import sys
from collections import Counter
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import soundfile as sf
import xlrd
from echo_depth import read, rows

DEV = ["sw140b_Coda_%d" % i for i in (7, 8, 28, 30, 31, 33, 36, 38)]
UNSURE = ["sw140b_Coda_27", "sw143a_Coda_8"]
SAME = {"sw140b_Coda_19": "sw140a_Coda_15", "sw140b_Coda_21": "sw140a_Coda_16"}


def sheet(path):
    s = xlrd.open_workbook(path).sheet_by_index(0)
    for i in range(1, s.nrows):
        r = s.row_values(i)
        yield r[1], r[2], [v for v in r[4:] if isinstance(v, float)]


def fisher(a, n, b, m):
    """one-sided: at least a of n fast when a + b of n + m are deeper"""
    k = a + b
    return sum(comb(n, i) * comb(m, k - i) for i in range(a, min(n, k) + 1)) / comb(n + m, k)


def table(units):
    f = [u["deeper"] for u in units if u["start"] == "fast"]
    s = [u["deeper"] for u in units if u["start"] == "slower"]
    p = fisher(sum(f), len(f), sum(s), len(s)) if f and s else float("nan")
    return f"fast {sum(f)} of {len(f)} deeper, slower {sum(s)} of {len(s)}, one-sided Fisher p {p:.4f}"


def trips(units):
    """Clips that may show one descent, one stay or one event on two tags count once."""
    out = []
    for u in units:
        o = next((v for v in reversed(out) if v["tag"] == u["tag"]), None)
        if o and o["start"] == u["start"] and o["deeper"] == u["deeper"]:
            if u["from"] >= o["to"] - 20 if u["deeper"] else u["number"] - o["number"] == 1:
                o.update(number=u["number"], to=u["to"], clips=o["clips"] + [u["clip"]])
                continue
        if not any(SAME.get(u["clip"]) in v["clips"] and v["start"] == u["start"] and v["deeper"] == u["deeper"] for v in out):
            out.append({**u, "clips": [u["clip"]]})
    return out


if __name__ == "__main__":
    dev = len(sys.argv) > 3
    names = [Path(p).stem for p in glob.glob(sys.argv[1] + "/*.xls")]
    names = sorted((n for n in names if (n in DEV) == dev), key=lambda n: (n[:6], int(n.split("_")[-1])))
    lines, units = [], []
    for name in names:
        every = list(sheet(f"{sys.argv[1]}/{name}.xls"))
        x, fs = sf.read(f"{sys.argv[1]}/{name}.flac")
        loud = max(q[1] for q in every)
        own = [q[2] for q in every if len(q[2]) >= 3 and q[2][-1] < len(x) / fs - .4 and (q[1] >= loud / 2 if dev else q[0] == 1)]
        own.sort(key=lambda c: c[0])
        if not own:
            continue
        t = np.array([c[0] for c in own])
        e = rows(x, fs, own, [v for q in every for v in q[2]])
        here = []
        for i, c in enumerate(own):
            if len(c) < 5:
                continue
            state, depth, rate, before, s, n = read(t, e, i)
            here.append(("fast" if c[4] - c[0] < .5 else "slower", state, depth, rate, before))
            lines.append([name, i + 1, here[-1][0], state] + ["" if v is None else round(float(v), 2) for v in (depth, rate, before, s)] + [n])
        for start in ("fast", "slower"):
            print(name, start, dict(Counter(h[1] for h in here if h[0] == start)))
        k = [h for h in here if h[1] in ("deeper", "not deeper")]
        if k:
            units.append({"clip": name, "tag": name[:6], "number": int(name.split("_")[-1]), "start": k[0][0], "deeper": k[0][1] == "deeper", "from": k[0][2], "to": k[-1][2], "before": k[0][4]})
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["clip", "wearer_coda", "start", "state", "depth_m", "rate_later", "rate_before", "score", "codas_used"])
        w.writerows(lines)
    sure = [u for u in units if u["clip"] not in UNSURE]
    main = trips(sure)
    for u in main:
        print("trip", *u["clips"], u["start"], "deeper" if u["deeper"] else "not deeper", f"from {u['from']:.0f} m", "earlier rate", "unknown" if u["before"] is None else f"{u['before']:+.2f} m/s")
    print("PRIMARY, trips     :", table(main))
    for day, tags in (("20 May", ("sw140a", "sw140b")), ("23 May", ("sw143a",))):
        print(day + "             :", table([u for u in main if u["tag"] in tags]))
    for tag in ("sw140a", "sw140b", "sw143a"):
        print("tag " + tag + "         :", table([u for u in main if u["tag"] == tag]))
    print("clips              :", table(sure))
    read_ = [{"start": l[2], "deeper": l[3] == "deeper"} for l in lines if l[3] in ("deeper", "not deeper") and l[0] not in UNSURE]
    print("codas              :", table(read_))
    print("trips, all clips   :", table(trips(units)))
    known = [u for u in main if u["before"] is not None]
    print(f"earlier movement   : sinking at 0.5 m/s or more forecasts {sum((u['before'] >= .5) == u['deeper'] for u in known)} of {len(known)} trips; the start {sum((u['start'] == 'fast') == u['deeper'] for u in known)} of them")
