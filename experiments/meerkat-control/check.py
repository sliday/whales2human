"""Second count of the main row, written from plan.md and sharing no code with score.py.

    python3 -I experiments/meerkat-control/check.py DIR
"""
import csv
import datetime
import gzip
import struct
import sys
from statistics import median

FOLDER = sys.argv[1]
UTC = datetime.timezone.utc


def grab(blob, name):
    """Numbers stored right after the variable called name, found by its name in the file."""
    tag = name.encode()
    at = blob.index(struct.pack(">i", len(tag)) + tag) + 4 + len(tag)
    kind, count = struct.unpack_from(">ii", blob, at)
    size, code = {14: (8, "d"), 13: (4, "i"), 10: (4, "i")}[kind & 255]
    return struct.unpack_from(f">{count}{code}", blob, at + 8)


def codes(blob):
    """The four-digit animal codes, in order: the first run of such strings after the name of the table."""
    at, out = blob.index(b"_indInfo"), []
    while True:
        n = struct.unpack_from(">i", blob, at)[0]
        if n == 4 and blob[at + 4:at + 8].isdigit():
            out.append(blob[at + 4:at + 8].decode())
            at += 8
            while blob[at:at + 2] != b"\x00\x04":
                at += 1
            at += 4
        elif out:
            return out
        else:
            at += 1


rows, done = {}, set()
for r in csv.DictReader(open(FOLDER + "/all_calls_sync_resolved_2023-09-10_cc_sn_filt_with_oor_anon.csv", encoding="latin1")):
    if r["isCall"] == "1" and r["focalType"] == "F":
        rows.setdefault(r["date"], []).append(r)
total = {"cues": 0, "left out": 0, 15: [0, 0.0], 30: [0, 0.0]}
moments = 0
for group in ("HM2017", "HM2019", "L2019"):
    blob = gzip.open(f"{FOLDER}/{group}_COORDINATES_all_sessions_anon.RData").read()
    pres = gzip.open(f"{FOLDER}/{group}_DATAPRESENCE_all_sessions_anon.RData").read()
    x, y = grab(blob, group + "_allX"), grab(blob, group + "_allY")
    heard, known = grab(pres, group + "_audioOn"), grab(pres, group + "_gpsOn")
    names = codes(blob)
    N = len(names)
    starts = [int(v) - 1 for v in grab(blob, group + "_dayIdx")]
    assert len(x) == N * starts[-1]
    at = blob.index(group.encode() + b"_timeLine")
    at = blob.index(b"\x00\x00\x00\x1320", at) + 4
    lines = []
    for day in range(len(starts) - 1):                # each time stamp takes 8 + 19 bytes
        lines.append(blob[at + starts[day] * 27:at + starts[day] * 27 + 19].decode())
    for day, stamp in enumerate(lines):
        date = stamp[:10].replace("-", "")
        if date not in rows:
            continue
        zero = datetime.datetime.fromisoformat(stamp).replace(tzinfo=UTC).timestamp()
        lo, hi = starts[day], starts[day + 1]
        when = {}
        for r in rows[date]:
            if "mo" in r["stn_call_type"].split():
                s = datetime.datetime.fromisoformat(r["t0GPS_UTC"]).replace(tzinfo=UTC).timestamp() - zero
                when.setdefault(r["ind"], []).append(s)
        steps = (hi - lo) // 10 + ((hi - lo) % 10 > 0)

        def spot(who, k):
            if not 0 <= k < steps:
                return None
            ok = [s for s in range(lo + k * 10 - 2, lo + k * 10 + 3) if lo <= s < hi and known[s * N + who] == 1 and x[s * N + who] == x[s * N + who]]
            return (median(x[s * N + who] for s in ok), median(y[s * N + who] for s in ok)) if len(ok) > 2 else None
        ears = [sum(heard[(lo + k * 10) * N + w] == 1 for w in range(N)) for k in range(steps)]

        def gap(a, b):
            return None if a is None or b is None else ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5
        for who, name in enumerate(names):
            path = [spot(who, k) for k in range(steps)]
            settled = [k >= 6 and gap(path[k], path[k - 6]) is not None and gap(path[k], path[k - 6]) <= 5 for k in range(steps)]
            table, cue, begin = {}, [], None
            for k in range(steps):
                if not settled[k]:
                    begin = None
                    continue
                if begin is None:
                    begin, used = k, False
                    length = next((j for j in range(k, steps) if not settled[j]), steps) - k
                if length < 7 or k < 24 or k + 12 >= steps or min(ears[k - 24:k + 1:6]) < 4:
                    continue
                if heard[(lo + k * 10) * N + who] != 1 or heard[(lo + k * 10 - 120) * N + who] != 1:
                    continue
                last = gap(path[k], path[k - 1])
                ahead = [gap(path[k], path[k + j]) for j in range(1, 13)]
                if last is None or last > 2 or None in ahead:
                    continue
                moments += 1
                recent = {w for w, ts in when.items() if any(0 <= k * 10 - s <= 120 for s in ts)}
                age = (k - begin) / 6
                key = (sum(age >= b for b in (2, 5, 10)), name in recent, last > 1)
                others = len(recent - {name})
                y15, y30 = max(ahead) >= 15, max(ahead) >= 30
                if others < 2:
                    table.setdefault(key, []).append((y15, y30))
                elif not used:
                    used = True
                    cue.append((key, y15, y30))
            for key, a, b in cue:
                ref = table.get(key, [])
                if len(ref) < 20:
                    total["left out"] += 1
                    continue
                total["cues"] += 1
                for D, v, j in ((15, a, 0), (30, b, 1)):
                    total[D][0] += v
                    total[D][1] += sum(z[j] for z in ref) / len(ref)
print(f"moments {moments}, cues {total['cues']}, left out {total['left out']}")
for D in (15, 30):
    print(f"{D} m: {total[D][0]} left, {total[D][1]:.1f} expected, ratio {total[D][0] / total[D][1]:.2f}")
