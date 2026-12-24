"""Independent H09 replay from raw times and the H02 case list, plus caller controls."""

from collections import Counter, defaultdict
import csv
from functools import lru_cache
import json
from math import exp, log
from pathlib import Path
from statistics import mean
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "second-gap-surprise")]
import check_surprise as audit
from check_structure import CUTOFF, LATER, TAGS, clean, load


def indexed(path):
    rows = load(path)
    result = {int(r["A"]): r for r in rows}
    if len(result) != len(rows):
        raise ValueError(f"Duplicate A in {path.name}")
    return result


def score(weighted, y):
    """CRPS = E|X-y| - E|X-X'|/2. Count each unordered pair once."""
    weight = moment = total = 0.0
    for x, w in sorted(weighted):
        total += w * (abs(x - y) - (x * weight - moment))
        moment += w * x
        weight += w
    assert abs(weight - 1) < 1e-10
    return total


def average(rows, field):
    groups = defaultdict(list)
    for r in rows:
        groups[r["tag"]].append(r[field])
    return mean(mean(g) for g in groups.values())


def clamp(y):
    return min(5.0, max(0.1, exp(y)))


class Recount:
    def __init__(self, src, folder):
        self.records, self.ids = audit.source(src)
        with src.open(encoding="utf-8-sig", newline="") as stream:
            self.bouts = {i: r["Bout"] for i, r in enumerate(csv.DictReader(stream), 2)}
        self.tag, self.rec, self.role, self.tail, self.pair, self.past = {}, {}, {}, {}, {}, {}
        for rec, seq in self.records.items():
            tag = rec[2:6]
            if tag not in TAGS:
                continue
            for i, role, t, complete in seq:
                if role == 1 or not complete or not audit.valid(i, t, seq):
                    continue
                if tag in CUTOFF and t[2] + 5 >= CUTOFF[tag]:
                    continue
                self.tag[i], self.rec[i], self.role[i] = tag, rec, role
                self.tail[i] = min(5.0, float(t[-1] - t[2]))
                self.pair[i] = tuple(int(x * 1000000) for x in audit.intervals(t))
            for i, role, t, _ in seq:
                if i in self.tag:
                    old = sorted(
                        (u[2], j)
                        for j, k, u, _ in seq
                        if j in self.tag and k == role and u[2] < t[0] - 5
                    )
                    self.past[i] = [j for _, j in old[-5:]]
        self.cases = {}
        core = indexed(folder / "surprise-cases.csv")
        assert len(core) == 186
        for i, r in core.items():
            if i not in self.tag:
                continue
            seq = self.records[r["rec"]]
            keys = {int(r[k]) for k in ("B_before", "B_last", "B_next") if r[k]}
            if any(not clean(r["tag"], t) for j, _, t, _ in seq if j in keys):
                continue
            audit.features(r, seq)
            self.cases[i] = r
        self.max_error = 0.0

    def check(self, actual, expected):
        diff = abs(actual - float(expected))
        if not diff < 1e-8:
            raise ValueError(f"disagreement {actual} vs {expected}")
        self.max_error = max(self.max_error, diff)

    def exclude(self, train, tag):
        return tuple(
            t
            for t in train
            if t != tag and (self.ids[tag] in ("0", "9999") or self.ids[t] != self.ids[tag])
        )

    @lru_cache(maxsize=64)
    def pool(self, train):
        ids = [i for i, t in self.tag.items() if t in train]
        return ids, mean(self.tail[i] for i in ids)

    @lru_cache(maxsize=10000)
    def forecast(self, i, train):
        ids, prior = self.pool(train)
        u, v = self.pair[i]
        distances = []
        for j in ids:
            x, y = self.pair[j]
            distances.append((round(log(x / u) ** 2 + log(y / v) ** 2, 12), j))
        neighbors = [j for _, j in sorted(distances)[:32]]
        history = mean([prior, prior] + [self.tail[j] for j in self.past[i]])
        return history, mean(self.tail[j] for j in neighbors), neighbors

    def caller(self, folder, dev, suffix):
        data = indexed(folder / f"ending-openings{suffix}.csv")
        assert set(data) == {i for i, t in self.tag.items() if t in dev + tuple(LATER)}
        rows = []
        for i, r in data.items():
            tag = self.tag[i]
            assert (r["tag"], r["rec"], int(r["role"]), r["bout"]) == (
                tag,
                self.rec[i],
                self.role[i],
                self.bouts[i],
            )
            train = self.exclude(dev, tag)
            assert list(train) == r["training"].split()
            h, n, neighbors = self.forecast(i, train)
            old = self.past[i]
            assert list(map(int, r["past"].split())) == old
            assert list(map(int, r["neighbors"].split())) == neighbors
            ids, _ = self.pool(train)
            weights = [(self.tail[j], 2 / len(ids) / (len(old) + 2)) for j in ids]
            weights.extend((self.tail[j], 1 / (len(old) + 2)) for j in old)
            y = self.tail[i]

            def mix(others):
                return score(
                    [(t, p * 0.5) for t, p in weights]
                    + [(self.tail[j], 0.5 / len(others)) for j in others],
                    y,
                )

            base, full = score(weights, y), mix(neighbors)
            for k, v in dict(H=h, N=n, F=(h + n) / 2, history=base, full=full, tail=y).items():
                self.check(v, r[k])
            result = dict(tag=tag, y=y, history=base, full=full, past=len(old))
            if not suffix:
                span = sum(self.pair[i])
                nearest = sorted((round(abs(log(sum(self.pair[j]) / span)), 12), j) for j in ids)[
                    :32
                ]
                result.update(pooled=mix(ids), span=mix([j for _, j in nearest]))
            rows.append(result)
        return rows

    def design(self, i, train):
        c = self.cases[i]
        h, n, _ = self.forecast(i, self.exclude(train, self.tag[i]))
        return dict(x=c["x"][:10] + [h, n], y=c["y"], tag=self.tag[i])

    @lru_cache(maxsize=32)
    def fit(self, train):
        sample = [self.design(i, train) for i in self.cases if self.tag[i] in train]
        return [audit.fit(sample, range(k), transform=clamp) for k in (4, 11, 12)]

    def wearer(self, folder, dev, suffix):
        data = indexed(folder / f"ending-returns{suffix}.csv")
        assert set(data) == {i for i in self.cases if self.tag[i] in dev + tuple(LATER)}
        rows = []
        for i, r in data.items():
            tag = self.tag[i]
            c = self.cases[i]
            assert all(
                c[k] == r[k]
                for k in ("rec", "tag", "role", "B_before", "B_last", "B_next", "agree")
            )
            train = self.exclude(dev, tag)
            models = self.fit(train)
            row = self.design(i, dev)
            self.check(exp(row["y"]), r["seconds"])
            self.check(row["x"][-2], r["H"])
            self.check(row["x"][-1], r["N"])
            self.check(models[-1][1], r["slope"])
            for k, (model, _) in zip(("pace", "base", "full"), models):
                prediction = model(row)
                self.check(prediction, r[k + "_s"])
                row[k] = (log(prediction) - row["y"]) ** 2
                self.check(row[k], r[k])

            def substitute(j):
                cue = self.forecast(j, train)[1]
                changed = dict(x=row["x"][:-1] + [cue])
                return (log(models[-1][0](changed)) - row["y"]) ** 2

            group = [
                j
                for j in data
                if self.rec[j] == self.rec[i]
                and self.bouts[j] == self.bouts[i]
                and self.role[j] == self.role[i]
            ]
            if len({self.forecast(j, train)[1] for j in group}) > 1:
                row["shift"] = mean(substitute(j) for j in group if j != i)
                self.check(row["shift"], r["shift"])
            else:
                assert not r["shift"]
            candidates = []
            for j, t in self.tag.items():
                if tag != t or self.rec[j] == self.rec[i] or self.bouts[j] == self.bouts[i]:
                    continue
                a, b = sum(self.pair[i]), sum(self.pair[j])
                if max(a, b) / min(a, b) <= 1.2:
                    candidates.append((abs(log(b / a)), j))
            if candidates:
                fake = min(candidates)[1]
                assert fake == int(r["decoy_id"])
                row["decoy"] = substitute(fake)
                self.check(row["decoy"], r["decoy"])
            else:
                assert not r["decoy_id"] and not r["decoy"]
            rows.append(row)
        return rows


def main(folder):
    report = json.loads((folder / "ending.json").read_text())
    check = Recount(folder / "inputs/retag.csv", folder)
    largest = Counter(r["tag"] for r in check.cases.values() if r["tag"] in audit.DEV).most_common(
        1
    )[0][0]
    assert largest == report["omitted"]
    diagnostics = {}
    for suffix in ("", "-refit"):
        dev = tuple(t for t in audit.DEV if not suffix or t != largest)
        caller = check.caller(folder, dev, suffix)
        wearer = check.wearer(folder, dev, suffix)
        check.check(check.fit(dev)[-1][1], report["refit_slope" if suffix else "slope"])
        for panel, tags in [("development", audit.DEV), ("later", LATER)]:
            a, b = ([r for r in rows if r["tag"] in tags] for rows in (caller, wearer))
            for part, base, key in (
                (a, "history", "refit_A" if suffix else "caller"),
                (b, "base", "refit_B" if suffix else "wearer"),
            ):
                expected = report[panel][key]
                assert len(part) == expected["n"]
                check.check(average(part, base), expected["base"])
                check.check(average(part, "full"), expected["full"])
                print(panel, key, len(part), average(part, base), average(part, "full"))
            if not suffix:
                diagnostics[panel] = {}
                for label, sub, key in [
                    ("pooled", a, "pooled"),
                    ("span", a, "span"),
                    ("past", [r for r in a if r["past"]], "history"),
                    ("positive", [r for r in a if r["y"] > 0], "history"),
                ]:
                    base, full = average(sub, key), average(sub, "full")
                    dates = set(r["tag"] for r in sub)
                    wins = sum(
                        mean(r[key] - r["full"] for r in sub if r["tag"] == t) > 0 for t in dates
                    )
                    diagnostics[panel][label] = dict(
                        n=len(sub),
                        base=base,
                        full=full,
                        gain_pct=100 * (1 - full / base),
                        wins=wins,
                        dates=len(dates),
                    )
                    print(panel, label, diagnostics[panel][label])
    print("H09 max absolute discrepancy", check.max_error)
    (folder / "ending-checks.json").write_text(
        json.dumps(diagnostics, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main(Path(sys.argv[1]))
