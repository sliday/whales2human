"""Replay the first-mark comparisons and ship-clock checks without the OSF file."""

import argparse
import csv
import sys
from hashlib import file_digest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from intervals import audit_columns, maker, rivals  # noqa: E402
from pings import pair, schedule, score_clocks  # noqa: E402

RC = "stretch_intervals.csv"
SHIP = "transmission_slots.csv"


def marks(table):
    a, b = [table[k][0] for k in maker.TEST[:2]]
    chains = maker.bouts(a, b + 4230)
    groups = [np.column_stack((t, t + d - 4230)) for t, d in (g.T for g in chains)]
    methods = dict(rivals((a, b), groups))
    for number, (chain, g) in enumerate(zip(chains, groups), 1):
        label = maker.maker(a, b + 4230, chain) or "-"
        for tag, t, x in zip(maker.TEST[:2], (a, b), g.T):
            rank = int(np.argmin(abs(t - x[0])))
            assert abs(t[rank] - x[0]) < 1e-8
            key = (
                number,
                tag,
                rank + 1,
                label,
                methods["occupied"][number - 1],
                methods["generic"][number - 1],
            )
            yield key, x


def write_extracts(folder, archive, clicks):
    ids, t, _, dur, label, _ = audit_columns(archive)
    with (folder / RC).open("x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "stretch",
                "tag",
                "first_rank",
                "edge",
                "occupied",
                "generic",
                "previous_row",
                "previous_start_s",
                "previous_end_s",
                "next_row",
                "next_start_s",
                "next_end_s",
            ]
        )
        for key, x in clicks:
            keep = (ids == 29 + maker.TEST.index(key[1])) & (label == b"RC") & (dur > 0)
            before = np.flatnonzero(keep & (t <= x[0]))
            after = np.flatnonzero(keep & (t > x[0]))
            prev = max(before, key=lambda i: (t[i] + dur[i], t[i]), default=None)
            nxt = min(after, key=lambda i: (t[i], -dur[i]), default=None)

            def fields(i):
                return ("", "", "") if i is None else (i + 1, t[i], t[i] + dur[i])

            w.writerow((*key, *fields(prev), *fields(nxt)))
    signals, slots, paths = schedule(archive)
    buckets = [[[] for _ in slots] for _ in paths]
    for k, offset in enumerate((0, 4230)):
        for start in t[(ids == 29 + k) & (label == b"SON")]:
            j = np.argmin(abs(slots - (start + offset)))
            buckets[k][j].append(str(start))
    with (folder / SHIP).open("x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "session",
                "slot",
                "signal",
                "t_s",
                "range_a_m",
                "range_b_m",
                "son_a_s",
                "son_b_s",
            ]
        )
        for j, stamp in enumerate(slots):
            w.writerow(
                (
                    j // 121 + 1,
                    j % 121 + 1,
                    signals[j],
                    stamp,
                    paths[0][j],
                    paths[1][j],
                    *["|".join(side[j]) for side in buckets],
                )
            )


def read(path):
    hashes = {
        RC: "6bcbfa3fe7176e4986708ed567603d11d6be2c71f5822425fe6dfd7aebc2d3b3",
        SHIP: "f07091cb027cd3d114674fb862f94c8215ad8f5728871b9dbfb7e0d25f28816f",
    }
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != hashes[path.name]:
            raise ValueError(f"Check {path.name} against the pinned extract")
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def rebuild(folder, clicks, joined):
    rows = read(folder / RC)
    reference = []
    intervals = {tag: set() for tag in maker.TEST[:2]}
    for row, (key, x) in zip(rows, clicks, strict=True):
        assert tuple(list(row.values())[:6]) == tuple(map(str, key))
        tag = row["tag"]
        for col in ("previous", "next"):
            if row[col + "_row"]:
                start, end = [
                    float(row[col + "_" + q + "_s"]) for q in ("start", "end")
                ]
                assert start < end and (start <= x[0]) == (col == "previous")
                intervals[tag].add((start, end))
        inside = bool(row["previous_row"]) and x[0] < float(row["previous_end_s"])
        if tag == maker.TEST[0]:
            reference.append([])
        if inside:
            reference[-1].append(tag[-1])
        if joined:
            row.update(
                first_s=x[0],
                last_s=x[-1],
                covered=int(inside),
                stretch_marks_s="|".join(map(str, x)),
            )
    if joined:
        with joined.open("x", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    sides = np.array([v[0] if len(v) == 1 else "=" if v else "-" for v in reference])
    print("RC first", "".join(sides))
    known = np.array([r["edge"] != "-" for r in rows[::2]]) & np.isin(sides, ["a", "b"])
    for name in ("edge", "occupied", "generic"):
        pred = np.array([r[name] for r in rows[::2]])
        use = known & (pred != "-")
        print(name, sum(use & (pred == sides)), sum(use))
    return [np.array(sorted(v)) for v in intervals.values()]


def sonar(rows):
    assert len(rows) == 363
    for j, r in enumerate(rows):
        assert (int(r["session"]), int(r["slot"])) == (j // 121 + 1, j % 121 + 1)
    slots = np.array([float(r["t_s"]) for r in rows])
    paths = [np.array([float(r[f"range_{k}_m"]) for r in rows]) for k in "ab"]
    starts = [
        np.array([float(t) for r in rows for t in r[f"son_{k}_s"].split("|") if t])
        for k in "ab"
    ]
    return pair(slots, paths, starts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("clicks", type=Path)
    cli.add_argument(
        "--joined",
        type=Path,
        help="New local CSV including S429C times. Keep outside the repository.",
    )
    cli.add_argument(
        "--extract", type=Path, help="Original OSF archive to regenerate the two tables"
    )
    cli.add_argument("--out", type=Path, help="Output directory for regenerated files")
    args = cli.parse_args()
    if bool(args.extract) != bool(args.out):
        cli.error("Use --extract and --out together")
    if not __debug__:
        cli.error("Enable assertions")
    table = maker.read(args.clicks)
    clicks = list(marks(table))
    folder = args.out or ROOT
    if args.extract:
        folder.mkdir(exist_ok=True, parents=True)
        write_extracts(folder, args.extract, clicks)
    full = rebuild(folder, clicks, args.joined)
    score_clocks(table, full, sonar(read(folder / SHIP)))


if __name__ == "__main__":
    main()
