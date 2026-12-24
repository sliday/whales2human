"""Second count of plan.md, written from its text alone, without sight of the first program.

python recount.py FOLDER    (FOLDER holds whales-*.csv, pairs-*.csv and inputs.csv of #2560)
"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ARRAY = {"canyon2018": "shru_2018_canyon", "rest2018": "shru_2018_canyon",
         "canyon2019": "shru_2019_canyon", "slope2019": "shru_2019_slope"}
DEALS = DRAWS = 4000
SEED = 7301
FATES = ("kept", "1 echo", "2 begins with the file", "3 ends with the file", "4 resumed")


def unix(name):
    return int(datetime.strptime(name, "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp())


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def file_ends(folder):
    """(array, file) -> second at which the file ends."""
    begins = defaultdict(set)
    for r in rows(folder / "inputs.csv"):
        array = next((a for a in set(ARRAY.values()) if a in r["file"]), None)
        if array:
            begins[array].add(Path(r["file"]).stem.removeprefix("SHRU_"))
    ends = {}
    for array, names in begins.items():
        names = sorted(names)
        for name, after in zip(names, names[1:] + [None]):
            full = unix(name) + 13740
            ends[array, name] = min(full, unix(after)) if after else full
    return ends


def read_tracks(folder):
    """(site, file) -> list of tracks; each track carries its fate. Sines in thousandths."""
    ends, files = file_ends(folder), defaultdict(list)
    for site, array in ARRAY.items():
        tracks = {int(r["whale"]): dict(id=int(r["whale"]), file=r["file"], first=int(r["first"]),
                                        last=int(r["last"]), sine=round(1000 * float(r["sine"])))
                  for r in rows(folder / f"whales-{site}.csv")}
        echoes = set()
        for r in rows(folder / f"pairs-{site}.csv"):
            if float(r["repeats"]) > .2 or float(r["twin"]) > .25:     # nan compares as False
                two = (tracks[int(r["whale"])], tracks[int(r["other"])])
                echoes.add(min(two, key=lambda t: (t["last"] - t["first"], -t["id"]))["id"])
        for t in tracks.values():
            files[site, t["file"]].append(t)
        for (where, name), group in files.items():
            if where != site:
                continue
            for t in group:
                resumed = any(o["id"] not in echoes and 0 <= o["first"] - t["last"] <= 600
                              and abs(o["sine"] - t["sine"]) < 50 for o in group if o is not t)
                t["fate"] = (1 if t["id"] in echoes else
                             2 if t["first"] - unix(name) < 60 else
                             3 if ends[array, name] - t["last"] < 600 else
                             4 if resumed else 0)
    return files


def form_pairs(files, fates, rng):
    """Per file: day, |sine| and beginning gaps of all couples, and per deal (row 0 is the
    observed order) whether each couple is heard together and how far apart its ends lie."""
    out = []
    for (_, name), group in files.items():
        kept = [t for t in group if t["fate"] in fates]
        if len(kept) < 2:
            continue
        first, last, sine = (np.array([t[k] for t in kept]) for k in ("first", "last", "sine"))
        length = np.tile(last - first, (DEALS + 1, 1))
        length[1:] = rng.permuted(length[1:], axis=1)
        end = first + length
        i, j = np.triu_indices(len(kept), 1)
        together = np.minimum(end[:, i], end[:, j]) - np.maximum(first[i], first[j]) >= 300
        out.append((name[:9], abs(sine[i] - sine[j]), abs(first[i] - first[j]),
                    together, abs(end[:, i] - end[:, j])))
    return out


def by_day(couples, near=300, sine=80, gap=(0, 10**9)):
    """day -> array (2, deals + 1): pairs and near pairs."""
    days = defaultdict(lambda: np.zeros((2, DEALS + 1)))
    for day, dsine, dfirst, together, dend in couples:
        pair = together & (dsine >= sine) & (dfirst >= gap[0]) & (dfirst <= gap[1])
        days[day] += [pair.sum(1), (pair & (dend <= near)).sum(1)]
    return dict(days)


def score(label, days, rng):
    table = np.array(list(days.values()))                       # day, pairs/near, deal
    pairs, near = table.sum(0)
    share = near[0] / pairs[0]
    dealt = near[1:].sum() / pairs[1:].sum()
    some = pairs[1:] > 0
    p = np.mean(near[1:][some] / pairs[1:][some] >= share - 1e-12)
    four = np.concatenate([table[:, :, 0], table[:, :, 1:].mean(2)], axis=1)
    drawn = rng.multinomial(len(four), np.full(len(four), 1 / len(four)), DRAWS) @ four
    drawn = drawn[(drawn[:, 0] > 0) & (drawn[:, 2] > 0)]
    low, high = np.percentile(100 * (drawn[:, 1] / drawn[:, 0] - drawn[:, 3] / drawn[:, 2]), [2.5, 97.5])
    print(f"{label:32} {pairs[0]:5.0f} {near[0]:5.0f} {share:9.4f} {dealt:9.4f} {100 * (share - dealt):+7.2f}"
          f"  [{low:+7.2f}, {high:+7.2f}]  {p:.4f} {np.sum(table[:, 0, 0] > 0):5d}")


def main(folder):
    rng = np.random.default_rng(SEED)
    files = read_tracks(folder)
    fates = Counter(t["fate"] for group in files.values() for t in group)
    print(f"tracks {sum(fates.values())}: " + ", ".join(f"{w} {fates[k]}" for k, w in enumerate(FATES)))
    couples = form_pairs(files, {0}, rng)
    print(f"files with two or more kept tracks {len(couples)}, on {len({c[0] for c in couples})} days")
    print(f"{'':32} pairs  near  observed  expected  per 100  95% by days          p      days")
    days = by_day(couples)
    score("planned", days, rng)
    top = max(days, key=lambda d: days[d][0, 0])
    score(f"without {top} ({days[top][0, 0]:.0f} pairs)", {d: v for d, v in days.items() if d != top}, rng)
    print("without a vote")
    score("ends within 2 minutes", by_day(couples, near=120), rng)
    score("ends within 10 minutes", by_day(couples, near=600), rng)
    score("begun under 3 minutes apart", by_day(couples, gap=(0, 179)), rng)
    score("begun 3 to 15 minutes apart", by_day(couples, gap=(180, 900)), rng)
    score("begun over 15 minutes apart", by_day(couples, gap=(901, 10**9)), rng)
    score("angles 0.2 apart or more", by_day(couples, sine=200), rng)
    score("resumed tracks left in", by_day(form_pairs(files, {0, 4}, rng)), rng)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
