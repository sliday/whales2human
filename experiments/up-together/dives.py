"""Deep dives of the whales of Irvine et al. 2019 (doi:10.5441/001/1.rj857167, CC0) from their depth records.

    python3 -I dives.py accessory.csv.zip > dives.csv

A dive is a stretch at 10 m or deeper that passes 200 m, with 10 minutes of record before it and an end on the record. For each tag the
commonest reading above 6 m is taken as the surface and subtracted. leaves: last second above 10 m. turns: last second below 80% of the
greatest depth. back: first second above 10 m again. No two whales are compared here."""
import collections
import csv
import datetime as dt
import hashlib
import io
import sys
import zipfile

HASH = "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"
UTC = dt.timezone.utc


def read(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASH:
            raise SystemExit("another version of the archive")
    z, day = zipfile.ZipFile(path), {}
    name = next(n for n in z.namelist() if n.endswith("accessory.csv") and "MACOSX" not in n)
    out = collections.defaultdict(list)
    rows = csv.reader(io.TextIOWrapper(z.open(name), "utf-8"))
    head = next(rows)
    w, t, v = (head.index(k) for k in ("individual-local-identifier", "timestamp", "bar:barometric-depth"))
    for r in rows:
        if r[v]:
            s = r[t]
            if s[:10] not in day:
                day[s[:10]] = dt.datetime.fromisoformat(s[:10]).replace(tzinfo=UTC).timestamp()
            out[r[w]].append((day[s[:10]] + int(s[11:13]) * 3600 + int(s[14:16]) * 60 + float(s[17:]), -float(r[v])))
    return {k: sorted(x) for k, x in out.items()}


def dives(x):
    zero = collections.Counter(z for _, z in x if z < 6).most_common(1)[0][0]
    x, out, i = [(t, z - zero) for t, z in x], [], 0
    while i < len(x):
        if x[i][1] < 10:
            i += 1
            continue
        j = i
        while j < len(x) and x[j][1] >= 10:
            j += 1
        deepest = max(z for _, z in x[i:j])
        if deepest >= 200 and i > 0 and x[i][0] - x[0][0] >= 600 and j < len(x):
            turn = max(t for t, z in x[i:j] if z >= .8 * deepest)
            out.append((x[i - 1][0], turn, x[j][0], deepest))
        i = j
    return out, zero


def main():
    print("whale,leaves,turns,back,deepest_m")
    for k, x in sorted(read(sys.argv[1]).items()):
        d, zero = dives(x)
        gap = max(b[0] - a[0] for a, b in zip(x, x[1:]))
        when = [dt.datetime.fromtimestamp(q[0], UTC).strftime("%Y-%m-%dT%H:%M:%SZ") for q in (x[0], x[-1])]
        print(f"{k}: {when[0]} to {when[1]}, {len(d)} dives, surface reads {zero:+.0f} m, longest break {gap:.0f} s", file=sys.stderr)
        for a in d:
            print(k, *(dt.datetime.fromtimestamp(q, UTC).strftime("%Y-%m-%dT%H:%M:%SZ") for q in a[:3]), f"{a[3]:.0f}", sep=",")


if __name__ == "__main__":
    main()
