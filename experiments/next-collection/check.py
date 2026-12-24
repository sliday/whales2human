"""Second count of the main numbers, written from plan.md. Shares no code with nextsea.py.
python3 -I check.py INPUTS. It does not test the made-up worlds or the variants."""
import csv, glob, math, sys
from datetime import datetime, timedelta

D = sys.argv[1].rstrip("/") + "/"
one = lambda p: glob.glob(D + p)[0]
EPOCH = datetime(1970, 1, 1)
pos = {}                    # (sea, whale) -> {hours: (x lat, lon)}


def put(sea, whale, when, lat, lon):
    pos.setdefault((sea, whale), set()).add(((when - EPOCH) / timedelta(hours=1), float(lat), float(lon)))


iso = lambda s: datetime.fromisoformat(s.replace(" ", "T")[:19])
for r in csv.DictReader(open(D + "swss-obis/swss.csv")):
    put("Mexico", r["whale"], iso(r["time"].rstrip("Z")), r["lat"], r["lon"])
for f, sea in (("irvine-gom-2011-2013/*GPS_data.csv", "Mexico"), ("irvine-gom-2011-2013/*Argos_data.csv", "Mexico"), ("irvine-goc-gps/gps.csv", "California")):
    for r in csv.DictReader(open(one(f))):
        if r["visible"] == "true" and r["manually-marked-outlier"] != "true" and r["location-lat"] and r.get("argos:lc", "3") not in ("A", "B", "Z"):
            put(sea, r["individual-local-identifier"] + r["timestamp"][:4], iso(r["timestamp"]), r["location-lat"], r["location-long"])
for r in csv.DictReader(open(D + "joyce-bahamas-4989990/ARGOS.csv", encoding="latin-1")):
    if r["Species"].startswith("Sperm") and r["Class"] in {"0", "1", "2", "3"}:
        put("Bahamas", r["PTT"], datetime.strptime(r["Date"], "%m/%d/%y %H:%M"), r["LastOfLatitude"], r["LastOfLongitude"])
for r in csv.DictReader(open(one("azores*/*.csv"))):
    if float(r["x.se"]) ** 2 + float(r["y.se"]) ** 2 <= 225:
        put("Azores", r["id"], iso(r["date"]), r["lat"], r["lon"])


def km(p, q):               # great circle distance, not the flat map of nextsea.py
    a, b, c, d = map(math.radians, (p[1], p[2], q[1], q[2]))
    return 12742 * math.asin(math.sqrt(math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2))


def move(p, q):             # km a day east, north
    n = 24 / (q[0] - p[0])
    f = math.cos(math.radians((p[1] + q[1]) / 2)) * 111.195
    e, u = (q[2] - p[2]) * f * n, (q[1] - p[1]) * 111.195 * n
    s = math.hypot(e, u)
    if s > 150:
        return None
    return (e * 80 / s, u * 80 / s) if s > 80 else (e, u)


season = {}
for (sea, w), P in pos.items():
    P = sorted(P)
    season.setdefault((sea, (EPOCH + timedelta(hours=P[0][0])).year), {})[w] = P


def partner(P, t):
    c = [(abs(p[0] - t), p[0], p) for p in P if abs(p[0] - t) <= 3 + 1e-9]
    return min(c)[2] if c else None


def agreement(units):
    L = [[sum(col) / len(v) for col in zip(*v)] for v in units.values()]
    r = lambda M: sum(m[0] for m in M) / math.sqrt(sum(m[1] for m in M) * sum(m[2] for m in M))
    z = lambda x: .5 * math.log((1 + x) / (1 - x))
    J = [z(r(L[:i] + L[i + 1:])) for i in range(len(L))]
    m, k = sum(J) / len(J), len(J)
    return r(L), z(r(L)), max(math.sqrt((k - 1) / k * sum((j - m) ** 2 for j in J)), (2 * k) ** -.5), k


def prod(a, b):
    return a[0] * b[0] + a[1] * b[1], a[0] ** 2 + a[1] ** 2, b[0] ** 2 + b[1] ** 2


found = {}
for key, W in season.items():
    S, names = [], sorted(W)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            free = -1
            for n, p in enumerate(W[a]):
                if p[0] < free:
                    continue
                r = partner(W[b], p[0])
                if not r:
                    continue
                for q in W[a][n + 1:]:
                    if 9.6 <= q[0] - p[0] + 1e-9 and q[0] - p[0] <= 38.4 + 1e-9:
                        s = partner(W[b], q[0])
                        if s and 9.6 <= s[0] - r[0] + 1e-9 and s[0] - r[0] <= 38.4 + 1e-9:
                            free = q[0]
                            u, v = move(p, q), move(r, s)
                            if km(p, r) <= 20 and u and v:
                                S.append((p[0], {a, b}, u, v))
                            break
    label = list(range(len(S)))          # spread labels until nothing changes
    change = True
    while change:
        change = False
        for i, x in enumerate(S):
            for j in range(i):
                if label[i] != label[j] and abs(x[0] - S[j][0]) <= 72 and x[1] & S[j][1]:
                    label[i] = label[j] = min(label[i], label[j])
                    change = True
    U = {}
    for x, m in zip(S, label):
        U.setdefault((m, x[0] // 24), []).append(prod(x[2], x[3]))
    found[key] = U
place = {}
for (sea, y), W in season.items():
    T = []
    for w, P in W.items():
        free = -1
        for n, p in enumerate(P):
            if p[0] >= free:
                for q in P[n + 1:]:
                    if q[0] - p[0] + 1e-9 >= 9.6:
                        if q[0] - p[0] <= 38.4 + 1e-9:
                            free = q[0]
                            if move(p, q):
                                T.append((p, w, move(p, q)))
                        break
    for i, x in enumerate(T):
        for v in T[i + 1:]:
            if x[1] != v[1] and abs(x[0][0] - v[0][0]) >= 48 and abs(x[0][1] - v[0][1]) < .19 and km(x[0], v[0]) <= 20:
                place.setdefault(sea, {}).setdefault((y, x[0][0] // 24), []).append(prod(x[2], v[2]))
base = {s: agreement(U) for s, U in place.items()}
est = {}
for key in sorted(found):
    if len(found[key]) >= 5:
        r, z, se, k = agreement(found[key])
        est[key] = (z - base[key[0]][1], math.hypot(se, base[key[0]][2]))
        print("%-10s %d  %+.3f  %d days   beyond the comparison %+.3f" % (*key, r, k, math.tanh(est[key][0])))
print("comparison:", {s: round(b[0], 3) for s, b in base.items()})
for nm, E in (("outside the Gulf of Mexico", [e for k, e in est.items() if k[0] != "Mexico"]), ("Gulf of Mexico", [e for k, e in est.items() if k[0] == "Mexico"])):
    k = len(E)
    best = None                          # smallest spread at which the weighted scatter is no larger than k - 1
    for i in range(20001):
        t2 = i / 10000
        w = [1 / (s * s + t2) for _, s in E]
        m = sum(a * e[0] for a, e in zip(w, E)) / sum(w)
        q = sum(a * (e[0] - m) ** 2 for a, e in zip(w, E))
        if q <= k - 1:
            break
    v = max(1, q / (k - 1)) / sum(w)
    q975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571}
    a, b = q975[k - 1] * math.sqrt(v), q975[k - 2] * math.sqrt(t2 + v)
    print("%s, %d seasons: average %+.3f (%+.3f to %+.3f), spread %.2f, a new season %+.3f to %+.3f" % (
        nm, k, *(math.tanh(x) for x in (m, m - a, m + a)), math.sqrt(t2), math.tanh(m - b), math.tanh(m + b)))
