"""Camera clock against tag clock, from photographs of the tagged whales as they dive. clocks.py PHOTOGRAPHS S19A S06_FOLDER"""
import csv, datetime, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.io import loadmat
sys.path.insert(0, str(Path(__file__).resolve().parent))
import photographs as ph

YEAR = {"106": 2014, "114": 2014, "119": 2014, "061": 2015, "078": 2015, "085": 2015, "090": 2015, "091": 2015, "097": 2015, "100": 2015, "115": 2016, "134": 2016}


# seconds between the starts of two tags of one day, from sounds that both recorded (T-1229). Elsewhere TagOnTime stands alone.
SOUND = [("sw119a", "sw119b", 1870.17), ("sw078a", "sw078b", 1224.22), ("sw078a", "sw078c", 2466.84), ("sw090a", "sw090b", 1449.72), ("sw091a", "sw091b", 2011.47)]
NEAR = 5
# the depth record of this tag leaves out some seconds (T-429): from this second on, add so many. Put in after a comment by @abarsegov on #2023
LOST = {"sw091a": (6432, 11.23)}


def starts(folder, tag):
    """Seconds since the tag began at which the whale last passed 10 m on the way to 100 m. The flukes come up a few seconds before."""
    m = loadmat(next(Path(folder).rglob(f"sw{YEAR[tag[2:5]] % 100}_{tag[2:]}prh*.mat")), variable_names=["p", "fs"]); fs = float(m["fs"].ravel()[0]); p = np.nan_to_num(m["p"].ravel().astype(float))
    out, deep = [], np.flatnonzero(p > 100)
    while len(deep):
        up = np.flatnonzero(p[:deep[0]] < 10)
        if len(up):
            s = up[-1] / fs; after, more = LOST.get(tag, (np.inf, 0)); out.append(s + more * (s > after))
        back = np.flatnonzero(p[deep[0]:] < 10)
        if not len(back):
            break
        deep = deep[deep > deep[0] + back[0]]
    return np.array(out)


def sun(day, second, lat=15.4, lon=-61.5, zone=-4):
    """Height of the sun in degrees off Dominica, to about half a degree."""
    n = (datetime.date.fromisoformat(day) - datetime.date(2000, 1, 1)).days + (second / 3600 - zone - 12) / 24
    g, L = math.radians(357.529 + 0.98560028 * n), 280.459 + 0.98564736 * n
    e, o = math.radians(L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)), math.radians(23.44)
    ra, dec = math.atan2(math.cos(o) * math.sin(e), math.cos(e)), math.asin(math.sin(o) * math.sin(e))
    h = math.radians((280.46062 + 360.98564737 * n + lon) % 360) - ra
    return math.degrees(math.asin(math.sin(math.radians(lat)) * math.sin(dec) + math.cos(math.radians(lat)) * math.cos(dec) * math.cos(h)))


if __name__ == "__main__":
    R = ph.rows(sys.argv[1]); D = ph.dives(R); on, who = {}, defaultdict(Counter)
    for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
        if r["Tag"][2:5] in YEAR and r["TagOnTime"].count(":") == 2:
            h, m, s = (int(float(x)) for x in r["TagOnTime"].split(":")); on[r["Tag"]] = h * 3600 + m * 60 + s
            if r["Focal"] not in ("", "0", "0.0"):
                who[r["Tag"]][r["IDN"]] += 1
    day = lambda k: (datetime.date(YEAR[k[2:5]], 1, 1) + datetime.timedelta(int(k[2:5]) - 1)).isoformat()
    true, group = dict(on), {k: k for k in on}
    for x, y, z in SOUND:
        true[y], group[y] = on[x] + z, x
    print("One line for a tag. Fit: photographed dives of the wearer that meet a dive in its depth record within 5 s, with one shift of the camera for the day.")
    print("A tag may be off by a whole hour. Last column: TagOnTime plus time on the tag, less the camera clock, in seconds.\n")
    print("day         tag     wearer  photographs of its dives while the tag was on  fit  of the day, next best shift  TagOnTime less camera")
    for d in sorted({day(k) for k in on}):
        pts = []
        for k in sorted(k for k in on if day(k) == d and who[k]):
            w = who[k].most_common(1)[0][0]; b = starts(sys.argv[3], k); end = b[-1] if len(b) else 0
            pts += [(k, true[k] + b - q[2]) for q in D if q[0] == w and q[1] == d and len(b) and min(abs(true[k] + h + b[0] - q[2]) for h in (0, 3600)) < 40000 and any(b[0] - 1800 <= q[2] - true[k] - h <= end + 1800 for h in (0, 3600))]
        def fits(o):
            """best hour for each clock, number of fits and which"""
            out = {}
            for g in {group[k] for k, _ in pts}:
                n = lambda h: [(k, x[np.abs(x + h - o).argmin()]) for k, x in pts if group[k] == g and np.abs(x + h - o).min() <= NEAR]
                h = max((0, 3600), key=lambda h: (len(n(h)), -h)); out[g] = (h, n(h))
            return out
        if not pts:
            continue
        count = {o: sum(len(v[1]) for v in fits(o).values()) for o in range(-600, 601)}; top = max(count.values()); o = round(np.median([o for o in count if count[o] == top and abs(o - min((q for q in count if count[q] == top), key=abs)) <= 2 * NEAR])); F = fits(o)
        other = max(v for q, v in count.items() if abs(q - o) > 4 * NEAR)
        for k in sorted({k for k, _ in pts}):
            v = [x - true[k] + on[k] for kk, x in F[group[k]][1] if kk == k]
            print(f"{d}  {k}  {who[k].most_common(1)[0][0]:6s} {sum(kk == k for kk, _ in pts):28d} {len(v):21d}  {top} against {other:<18d}  {', '.join(f'{x:+.0f}' for x in v) or '-'}")
    print("\nSun above the horizon at the first photograph of a named whale, if the camera is right and if it is an hour fast:")
    for d in ("2015-04-01", "2015-04-07", "2015-04-10"):
        s = min(r["s"] for r in R if r["day"] == d and r["whale"] not in ("", "0")); print(f"{d}  {datetime.timedelta(seconds=s)}  {sun(d, s):+.0f} degrees, {sun(d, s - 3600):+.0f} degrees")
