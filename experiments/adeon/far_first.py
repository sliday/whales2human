"""What the plan for 2017-2018 reports next to the score, without a vote. Written before the directions of that season were scored.

    python3 far_first.py far-first-test.csv.gz          from the tables, a minute
    python3 far_first.py files far-first-files.csv WORK [WORK ...]     every recording read: bytes and MD5 of its four files, from the archive (written after the score)"""
import csv
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

import far

HERE = Path(__file__).resolve().parent
LAST_FIRST = dict(vac="20181112", hat="20181111", jax="20181107", chb="20181030")     # recorders of the next season start
LAST_TEST = dict(hat="20191019", chb="20191031", jax="20200112")
REPS = 10000


def until(files, last):
    return {k: v for k, v in files.items() if k[1][3:] < last.get(k[1][:3], "9")}


def by_recording(files):
    """station-day, then the two sums of the score, one row per recording with a pair"""
    out = []
    for k, v in files.items():
        _, x = far.pairs({k: v})
        n = x[:, 0] * x[:, 1] * x[:, 2]
        if abs(n).sum() > 0:                                                 # a pair without any drift has no weight
            out.append((k[1], n.sum(), abs(n).sum(), len(x)))
    return np.array([r[0] for r in out]), np.array([r[1:] for r in out], float).reshape(-1, 3)


def equal_days(day, r, rng):
    """every station-day counts the same, however many pairs it has"""
    u, i = np.unique(day, return_inverse=True)
    s = np.bincount(i, r[:, 0]) / np.bincount(i, r[:, 1])
    q = np.percentile(s[rng.integers(0, len(s), (REPS, len(s)))].mean(1), [2.5, 97.5])
    return s.mean(), q, s


def days_differ(day, r, rng):
    """Do recordings of one day agree more than recordings of different days? The recordings are dealt to the days at random, as many to each."""
    u, i = np.unique(day, return_inverse=True)

    def spread(k):
        N, M = np.bincount(i, r[k, 0]), np.bincount(i, r[k, 1])
        return (N ** 2 / M).sum() - N.sum() ** 2 / M.sum()
    s, null = spread(np.arange(len(i))), np.array([spread(rng.permutation(len(i))) for _ in range(REPS)])
    return s / null.mean(), (1 + (null >= s).sum()) / (REPS + 1), (np.bincount(i) > 1).sum()


def show(name, files, rng):
    day, x = far.pairs(files)
    if len(np.unique(day)) < 3:
        return print(f"{name}: {len(x)} pairs on {len(np.unique(day))} station-days, too few")
    s, q, N, _ = far.agree(day, *x[:, :3].T)
    d, r = by_recording(files)
    e, eq, each = equal_days(d, r, rng)
    ratio, p, many = days_differ(d, r, rng)
    print(f"{name}: {len(x)} pairs, {len(d)} recordings, {len(N)} station-days, {(N > 0).sum()} above 0")
    print(f"  score {s:+.2f} ({q[0]:+.2f} to {q[1]:+.2f}). Equal days {e:+.2f} ({eq[0]:+.2f} to {eq[1]:+.2f})")
    print(f"  days differ {ratio:.2f} times as much as chance, p {p:.4f}, {many} days with more than one recording")
    v = far.strangers(files)
    print(f"  strangers 95% below {np.percentile(v, 95):+.2f}, p {(1 + (v >= s).sum()) / (len(v) + 1):.4f}")


def files(out, works):
    api = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
    with open(out, "w") as f:
        f.write("recording,bytes,md5_1,md5_2,md5_3,md5_4\n")
        for w in map(Path, works):
            index, md5 = {r[0].split(".flac")[0]: r for r in json.loads((w / "index.json").read_text())["files"]}, {}
            need = sorted(p.stem for p in (w / "clicks").glob("*.npz"))
            for folder in sorted({n.rsplit("/", 1)[0] for k in need for n in index[k][2]}):
                q = dict(prefix=folder + "/", maxResults=1000, fields="nextPageToken,items(name,md5Hash)")
                while True:
                    with urllib.request.urlopen(api + urllib.parse.urlencode(q), timeout=60) as r:
                        page = json.load(r)
                    md5.update({x["name"]: x["md5Hash"] for x in page.get("items", [])})
                    if "nextPageToken" not in page:
                        break
                    q["pageToken"] = page["nextPageToken"]
            f.writelines(f"{k},{index[k][1]},{','.join(md5[n] for n in index[k][2])}\n" for k in need)


def main():
    if sys.argv[1:2] == ["files"]:
        return files(sys.argv[2], sys.argv[3:])
    rng = np.random.default_rng(0)
    spent = {r["station_day"] for r in csv.DictReader(open(HERE / "far-spent.csv"))}
    second = until(far.read(HERE / "far-test.csv.gz")[0], LAST_TEST)
    third = far.read(HERE / "far-development.csv.gz")[0]
    unread = {k: v for k, v in second.items() if k[1] not in spent}
    first = until(far.read(sys.argv[1])[0], LAST_FIRST) if len(sys.argv) > 1 else {}
    if first:
        show("2017-2018, this test", first, rng)
        show("Every unread day of both seasons", first | unread, rng)
    show("2018-2019, the earlier test", unread, rng)
    show("2018-2019, all days", second, rng)
    show("2019-2020, development", third, rng)
    if first:
        show("All three seasons, all days", first | second | third, rng)


if __name__ == "__main__":
    main()
