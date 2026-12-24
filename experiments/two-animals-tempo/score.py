"""Does the shared tempo survive when the two voices must be two whales?

Rules and constants are in plan.md, next to this file. Needs NumPy.

    python3 -I score.py controls S19A.csv        # planted and made data, no real arm
    python3 -I score.py score S19A.csv S01.csv   # the real arms and the decision
"""

from __future__ import annotations

import csv
import hashlib
import math
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA = {
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}
FAR_S = 15.0
MIN_GAP_S = 0.015
DUP_S = 0.002
COPY_S = 0.005
ECHO_S = 3.0
SIZE_MIN_MS = 0.3
SIZE_RATIO = 0.6
QUAL_MS = 0.15
SUSPECT_MS = 0.1
MIN_DAY_CODAS = 10
MIN_SPLIT = 6
SEED = 1866
DRAWS = 1999
WORLD_DRAWS = 199
WORLDS = 200
SPLITS = 200
TARGET = 0.04
WRONG_LABELS = 0.10
# arm: (which near pairs count, which far pairs count)
ARMS = {
    "ALL": ("ALL", "ALL"),
    "OVERLAP": ("OVERLAP", "OVERLAP"),
    "SIZE": ("SIZE", "SIZE"),
    "BOTH": ("BOTH", "BOTH"),
    "SUSPECT": ("SUSPECT", "SUSPECT"),
}
DECIDING = ("ALL", "OVERLAP", "SIZE")
ROW_KEY = "ex", "label", "t"  # one voice of one exchange is one run of rows


def read(path: str, src: str) -> list[dict]:
    """Return the kept codas of one table, one copy of each call seen on two tags."""
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[src]:
        sys.exit(f"{src}: checksum differs from the pinned release, see plan.md")
    rows, seen = [], defaultdict(list)
    for r in csv.DictReader(data.decode("utf-8-sig").splitlines()):
        try:
            t, nf = float(r["TsTo"]), float(r["nClicks"])
            n = int(nf)
            gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
        except (KeyError, TypeError, ValueError):
            continue
        label = (r.get("Whale") or "").strip()
        if (
            n != nf
            or n < 3
            or not math.isfinite(t)
            or label.upper() in ("", "NA", "#N/A")
        ):
            continue
        if not all(math.isfinite(g) and g >= MIN_GAP_S for g in gaps):
            continue
        if src == "S19A":
            tag = r["Tag"].strip()
            day, ex = tag[:-1], (tag, (r.get("Bout") or "").strip() or r["REC"].strip())
            ipi = []
            for k in range(1, 41):
                try:
                    v = float(r[f"IPI{k}"])
                except (KeyError, TypeError, ValueError):
                    continue
                if v > 0:
                    ipi.append(v)
            focal = (r.get("Focal") or "").strip() in ("1", "1.0")
        else:
            m = re.match(r"(sw\d+)[a-z]?", r["REC"].strip())
            if not m:
                continue
            tag, day, ex, ipi, focal = (
                m.group(0),
                m.group(1),
                (r["REC"].strip(),),
                [],
                False,
            )
        if any(
            p != tag and max(abs(a - b) for a, b in zip(gaps, q, strict=True)) <= DUP_S
            for p, q in seen[day, n]
        ):
            continue
        seen[day, n].append((tag, gaps))
        med = statistics.median(gaps)
        rows.append(
            {
                "day": day,
                "ex": ex,
                "label": label,
                "t": t,
                "gaps": gaps,
                "focal": focal,
                "type": (r.get("guy_coda_type") or "").strip(),
                "kind": (n, tuple(g > 1.5 * med for g in gaps)),
                "tempo": math.log(sum(gaps) / len(gaps)),
                "ipi": statistics.median(ipi) if len(ipi) >= 3 else math.nan,
                "good": len(ipi) >= 3 and max(ipi) - min(ipi) <= QUAL_MS,
            }
        )
    by_kind = defaultdict(list)
    for r in rows:
        by_kind[r["kind"]].append(r["tempo"])
    for r in rows:
        r["z"] = r["tempo"] - sum(by_kind[r["kind"]]) / len(by_kind[r["kind"]])
    rows.sort(key=lambda r: [r[k] for k in ROW_KEY])
    return rows


class Corpus:
    """Codas in voice order, with the pair tables of every exchange."""

    def __init__(self, rows: list[dict], days: list[str] | None = None) -> None:
        self.rows = rows
        self.z = np.array([r["z"] for r in rows])
        self.days = days or sorted({r["day"] for r in rows})
        self.day = np.array([self.days.index(r["day"]) for r in rows])
        runs = defaultdict(list)
        for i, r in enumerate(rows):
            runs[r["ex"], r["label"]].append(i)
        sizes = [len(run) for run in runs.values()]
        self.run_sizes = np.array(sizes)
        self.run_start = np.repeat([run[0] for run in runs.values()], sizes)
        self.run_size = np.repeat(sizes, sizes)
        self.run_of = np.repeat(np.arange(len(sizes)), sizes)
        self.pos = np.arange(len(rows)) - self.run_start
        ex = defaultdict(list)
        for i, r in enumerate(rows):
            ex[r["ex"]].append(i)
        self.ex = [np.array(v) for v in ex.values()]
        self.pairs = [self._pairs(idx) for idx in self.ex]

    def rotate(
        self, rng: np.random.Generator, z: np.ndarray | None = None
    ) -> np.ndarray:
        """Turn every voice's tempos along its own codas by a random number of places."""
        z = self.z if z is None else z
        k = (rng.random(len(self.run_sizes)) * self.run_sizes).astype(int)
        return z[self.run_start + (self.pos + k[self.run_of]) % self.run_size]

    def _pairs(self, idx: np.ndarray) -> dict:
        """Pair tables of one exchange: time apart, echoes, and each certificate."""
        rows = [self.rows[i] for i in idx]
        n = len(rows)
        t = np.array([r["t"] for r in rows])
        clicks = [r["t"] + np.concatenate(([0.0], np.cumsum(r["gaps"]))) for r in rows]
        last = np.array([c[-1] for c in clicks])
        labels = sorted({r["label"] for r in rows})
        lab = np.array([labels.index(r["label"]) for r in rows])
        echo = np.zeros((n, n), bool)
        cert = np.zeros(
            (len(labels), len(labels)), int
        )  # overlapping coda pairs of two voices
        order = np.argsort(t, kind="stable")
        for p, a in enumerate(order):
            for b in order[p + 1 :]:
                if t[b] > max(last[a], t[a] + ECHO_S):
                    break
                ga, gb = rows[a]["gaps"], rows[b]["gaps"]
                copy = (
                    len(ga) == len(gb)
                    and max(abs(x - y) for x, y in zip(ga, gb, strict=True)) <= COPY_S
                )
                if copy and t[b] - t[a] <= ECHO_S:
                    echo[a, b] = echo[b, a] = True
                if copy or lab[a] == lab[b] or t[b] > last[a]:
                    continue
                in_b = np.count_nonzero((clicks[a] >= t[b]) & (clicks[a] <= last[b]))
                in_a = np.count_nonzero((clicks[b] >= t[a]) & (clicks[b] <= last[a]))
                if in_a >= 2 and in_b >= 2:
                    cert[lab[a], lab[b]] = cert[lab[b], lab[a]] = (
                        cert[lab[a], lab[b]] + 1
                    )
        ipi = np.array([r["ipi"] for r in rows])
        good = np.array([r["good"] for r in rows])
        both_good = good[:, None] & good[None, :]
        with np.errstate(invalid="ignore"):
            apart = np.abs(ipi[:, None] - ipi[None, :])
            ratio = np.minimum(ipi[:, None], ipi[None, :]) / np.maximum(
                ipi[:, None], ipi[None, :]
            )
            size = both_good & (apart >= SIZE_MIN_MS) & (ratio >= SIZE_RATIO)
            alike = both_good & (apart < SUSPECT_MS)
        overlaps = cert[lab[:, None], lab[None, :]]
        overlap = overlaps > 0
        other = (lab[:, None] != lab[None, :]) & ~echo
        return {
            "idx": idx,
            "lab": lab,
            "nlab": len(labels),
            "dt": t[:, None] - t[None, :],
            "echo": echo,
            "size": size,
            "certified": int(np.triu(cert > 0).sum()),
            "overlaps": overlaps,
            "echoes": int(np.triu(echo & (lab[:, None] != lab[None, :])).sum()),
            "ALL": other,
            "OVERLAP": other & overlap,
            "SIZE": other & size,
            "BOTH": other & overlap & size,
            "SUSPECT": other & ~overlap & alike,
        }

    def arm(self, name: str, near_s: float = 15.0, near_min: float = 0.0) -> Arm:
        near_mask, far_mask = ARMS[name]
        I, J, C, scored, npairs = [], [], [], [], 0
        for p in self.pairs:
            near = p[near_mask] & (p["dt"] > near_min) & (p["dt"] <= near_s)
            c, ok, k = coefficients(
                near, p[far_mask] & (np.abs(p["dt"]) > FAR_S), p["lab"]
            )
            i, j = np.nonzero(c)
            I.append(p["idx"][i])
            J.append(p["idx"][j])
            C.append(c[i, j])
            scored.append(p["idx"][ok])
            npairs += k
        return Arm(self, name, *map(np.concatenate, (I, J, C, scored)), npairs)


def coefficients(
    near: np.ndarray, far: np.ndarray, lab: np.ndarray
) -> tuple[np.ndarray, np.ndarray, int]:
    """Weights c with step(i) = sum over j of c[i, j] * |z(i) - z(j)|, and the codas that have a step."""
    n = len(lab)
    c, voices, npairs = np.zeros((n, n)), np.zeros(n), 0
    for w in range(int(lab.max()) + 1):
        cols = lab == w
        nn, nf = near[:, cols].sum(1), far[:, cols].sum(1)
        ok = (nn > 0) & (nf > 0)
        if ok.any():
            pick = np.ix_(ok, cols)
            c[pick] += far[pick] / nf[ok, None] - near[pick] / nn[ok, None]
            voices += ok
            npairs += int(near[pick].sum())
    ok = voices > 0
    c[ok] /= voices[ok, None]
    return c, ok, npairs


class Arm:
    """The pairs of one arm, as weights on |z(i) - z(j)|."""

    def __init__(self, corpus: Corpus, name: str, I, J, C, scored, npairs: int) -> None:
        self.name, self.I, self.J, self.C, self.npairs = name, I, J, C, npairs
        self.nd = len(corpus.days)
        self.pair_day = corpus.day[I]
        self.codas = np.bincount(corpus.day[scored], minlength=self.nd)
        self.counts = self.codas >= MIN_DAY_CODAS

    def by_day(self, z: np.ndarray) -> np.ndarray:
        """Mean step of each day's scored codas."""
        apart = self.C * np.abs(z[self.I] - z[self.J])
        return np.bincount(
            self.pair_day, weights=apart, minlength=self.nd
        ) / np.maximum(self.codas, 1)

    def value(self, z: np.ndarray) -> float:
        return (
            float(self.by_day(z)[self.counts].mean()) if self.counts.any() else math.nan
        )


def interval(
    day_values: np.ndarray, rng: np.random.Generator, draws: int
) -> tuple[float, float]:
    if len(day_values) == 0:
        return math.nan, math.nan
    means = day_values[rng.integers(0, len(day_values), (draws, len(day_values)))].mean(
        1
    )
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def test(
    corpus: Corpus, arms: list[Arm], z: np.ndarray, rng: np.random.Generator, draws: int
) -> dict:
    """Value, day interval, rotation mean and rotation p of each arm for one set of tempos."""
    out = {}
    for a in arms:
        lo, hi = interval(a.by_day(z)[a.counts], rng, draws)
        out[a.name] = {"value": a.value(z), "lo": lo, "hi": hi, "ge": 0, "null": 0.0}
    for _ in range(draws):
        zr = corpus.rotate(rng, z)
        for a in arms:
            o, v = out[a.name], a.value(zr)
            o["ge"] += v >= o["value"] - 1e-12
            o["null"] += v / draws
    for o in out.values():
        o["p"] = (1 + o["ge"]) / (draws + 1)
        o["pass"] = o["lo"] > 0 and o["p"] <= 0.05
    return out


def decide(res: dict) -> str:
    a, o, s = (res[k] for k in DECIDING)
    if not a["pass"]:
        return "NO STEP TO EXPLAIN"
    if o["pass"] and s["pass"]:
        return "LABELS DO NOT EXPLAIN IT"
    if all(x["value"] <= a["value"] / 3 and x["hi"] < a["value"] for x in (o, s)):
        return "LABELS MAY EXPLAIN IT"
    return "UNDECIDED"


def planted_split(corpus: Corpus, rng: np.random.Generator, wearer_only: bool) -> dict:
    """Cut single voices into two false voices and score only the false pairs."""
    groups = []
    for p in corpus.pairs:
        for w in range(p["nlab"]):
            m = np.nonzero(p["lab"] == w)[0]
            wearer = all(corpus.rows[i]["focal"] for i in p["idx"][m])
            if len(m) >= MIN_SPLIT and (wearer or not wearer_only):
                pick = np.ix_(m, m)
                groups.append(
                    (p["idx"][m], p["dt"][pick], p["echo"][pick], p["size"][pick])
                )
    steps, near_all, near_size = [], 0, 0
    for _ in range(SPLITS):
        total, codas = np.zeros(len(corpus.days)), np.zeros(len(corpus.days))
        for idx, dt, echo, size in groups:
            half = rng.integers(0, 2, len(idx))
            false_pair = (half[:, None] != half[None, :]) & ~echo
            near = false_pair & (dt > 0) & (dt <= 15.0)
            c, ok, _n = coefficients(near, false_pair & (np.abs(dt) > FAR_S), half)
            z = corpus.z[idx]
            step = (c * np.abs(z[:, None] - z[None, :])).sum(1)
            np.add.at(total, corpus.day[idx][ok], step[ok])
            np.add.at(codas, corpus.day[idx][ok], 1)
            near_all += int(near.sum())
            near_size += int((near & size).sum())
        counts = codas >= MIN_DAY_CODAS
        steps.append((total[counts] / codas[counts]).mean())
    return {
        "voices": len(groups),
        "W": float(np.mean(steps)),
        "days": int(counts.sum()),
        "slip": near_size / max(near_all, 1),
        "near": near_all // SPLITS,
    }


def controls(s19a: str) -> None:
    corpus = Corpus(read(s19a, "S19A"))
    rng = np.random.default_rng(SEED)
    names = (*DECIDING, "BOTH")
    print(
        f"S19A kept codas {len(corpus.rows)}, days {len(corpus.days)}, exchanges {len(corpus.ex)}"
    )
    print("\n1. Planted split: one voice cut in two, false pairs only")
    for wearer in (True, False):
        r = planted_split(corpus, rng, wearer)
        print(
            f"   {'wearer voices' if wearer else 'all voices   '}: {r['voices']} voices, {r['days']} days, "
            f"false near pairs per split {r['near']}, step W {r['W']:+.4f}, "
            f"pass the size certificate {100 * r['slip']:.1f}%, "
            "pass OVERLAP 0.0% (a voice has no overlap with itself)"
        )
    arms = [corpus.arm(n) for n in names]
    for a in arms:
        print(
            f"   arm {a.name}: days that count {int(a.counts.sum())}, "
            f"codas {int(a.codas[a.counts].sum())}, near pairs {a.npairs}"
        )
    chol = []
    for idx in corpus.ex:
        t = np.array([corpus.rows[i]["t"] for i in idx])
        cov = np.exp(-np.abs(t[:, None] - t[None, :]) / 10.0) + 1e-9 * np.eye(len(t))
        chol.append(np.linalg.cholesky(cov))

    def world(sd: float) -> np.ndarray:
        z = corpus.rotate(rng)
        if sd:
            for idx, low in zip(corpus.ex, chol, strict=True):
                z[idx] += sd * (low @ rng.standard_normal(len(idx)))
        return z

    def mislabelled() -> tuple[Corpus, list[Arm]]:
        """No link between voices, then some codas credited to another voice of their exchange."""
        rows = [
            dict(r, z=float(v))
            for r, v in zip(corpus.rows, corpus.rotate(rng), strict=True)
        ]
        voices = defaultdict(set)
        for r in rows:
            voices[r["ex"]].add(r["label"])
        for r in rows:
            others = sorted(voices[r["ex"]] - {r["label"]})
            if others and rng.random() < WRONG_LABELS:
                r["label"] = others[rng.integers(len(others))]
        rows.sort(key=lambda r: [r[k] for k in ROW_KEY])
        made = Corpus(rows, corpus.days)
        return made, [made.arm(n) for n in names]

    def tally(title: str, results: list[dict], may_explain: bool = False) -> None:
        n = len(results)
        print(f"   {title} ({n} worlds)")
        print(
            "      passes: "
            + ", ".join(
                f"{k} {100 * sum(r[k]['pass'] for r in results) / n:.0f}%"
                for k in names
            )
        )
        print(
            "      mean step: "
            + ", ".join(
                f"{k} {np.mean([r[k]['value'] for r in results]):+.4f}" for k in names
            )
        )
        verdicts = defaultdict(int)
        for r in results:
            verdicts[decide(r)] += 1
        print(
            "      verdicts: "
            + ", ".join(f"{k} {100 * v / n:.0f}%" for k, v in sorted(verdicts.items()))
        )
        if may_explain:
            low = {
                k: sum(
                    r[k]["value"] <= TARGET / 3 and r[k]["hi"] < TARGET for r in results
                )
                for k in DECIDING[1:]
            }
            print(
                "      arm at most a third of .04 with upper end below .04: "
                + ", ".join(f"{k} {100 * v / n:.0f}%" for k, v in low.items())
            )

    sds = (0, 0.05, 0.1, 0.15, 0.2, 0.3)
    rise = [float(np.mean([arms[0].value(world(sd)) for _ in range(30)])) for sd in sds]
    sd = float(np.interp(TARGET, [r - rise[0] for r in rise], sds))
    print(
        f"\n3. Made worlds. A shared part of sd {sd:.3f} raises ALL by {TARGET} "
        f"(rise by sd: {', '.join(f'{s}: {r - rise[0]:+.4f}' for s, r in zip(sds, rise, strict=True))})"
    )
    tally(
        "Shared tempo between all voices",
        [test(corpus, arms, world(sd), rng, WORLD_DRAWS) for _ in range(WORLDS)],
    )
    tally(
        "No link between voices",
        [test(corpus, arms, world(0.0), rng, WORLD_DRAWS) for _ in range(WORLDS)],
        may_explain=True,
    )
    results = []
    for _ in range(WORLDS):
        made, made_arms = mislabelled()
        results.append(test(made, made_arms, made.z, rng, WORLD_DRAWS))
    tally(
        f"No link between voices, {100 * WRONG_LABELS:.0f}% of codas given a wrong label",
        results,
    )


def report(
    corpus: Corpus,
    names: tuple[str, ...],
    rng: np.random.Generator,
    near_s: float,
    near_min: float,
) -> dict:
    arms = [corpus.arm(n, near_s, near_min) for n in names]
    res = test(corpus, arms, corpus.z, rng, DRAWS)
    print(
        f"\n   near = {near_min:g} to {near_s:g} s before, far = over {FAR_S:g} s away"
    )
    print(
        "   arm       days codas near pairs   step    95% interval        p      rotated  days>0  "
        "one day out         codas equal  all days"
    )
    for a in arms:
        o, d = res[a.name], a.by_day(corpus.z)
        v = d[a.counts]
        out = [(v.sum() - x) / (len(v) - 1) for x in v] if len(v) > 1 else [math.nan]
        equal = (d * a.codas).sum() / max(a.codas.sum(), 1)
        print(
            f"   {a.name:9s} {len(v):3d} {int(a.codas[a.counts].sum()):6d} {int(((a.C < 0) & a.counts[a.pair_day]).sum()):8d}   {o['value']:+.4f}  "
            f"[{o['lo']:+.4f}, {o['hi']:+.4f}]  {o['p']:.4f}  {o['null']:+.4f}  {int((v > 0).sum()):2d}/{len(v):<2d}   "
            f"[{min(out):+.4f}, {max(out):+.4f}]  {equal:+.4f}     "
            f"{d[a.codas > 0].mean():+.4f} ({int((a.codas > 0).sum())})"
        )
        o["days"] = {
            corpus.days[k]: (float(d[k]), int(a.codas[k]))
            for k in np.nonzero(a.codas)[0]
        }
    return res


def score(s19a: str, s01: str) -> None:
    rng = np.random.default_rng(SEED)
    corpus = Corpus(read(s19a, "S19A"))
    print(
        f"S19A: kept codas {len(corpus.rows)}, days {len(corpus.days)}, exchanges {len(corpus.ex)}, "
        f"pairs of voices with an overlap {sum(p['certified'] for p in corpus.pairs)}, "
        f"echo pairs left out {sum(p['echoes'] for p in corpus.pairs)}"
    )
    main = report(corpus, tuple(ARMS), rng, 15.0, 0.0)
    w = planted_split(corpus, rng, True)["W"]
    print("\n   Step by day (codas), " + " / ".join(DECIDING))
    for d in corpus.days:
        cells = (main[a]["days"].get(d) for a in DECIDING)
        print(
            f"      {d}: "
            + "  ".join(
                f"{c[0]:+.4f} ({c[1]:4d})" if c else "       -       " for c in cells
            )
        )
    print(
        f"\n   A wearer's voice cut in two gives a step of {w:+.4f}. ALL is {main['ALL']['value']:+.4f}, "
        f"so {100 * main['ALL']['value'] / w:.0f}% of near pairs would have to be one whale."
    )
    print(f"\nDECISION (S19A, 15 s): {decide(main)}")
    print("\nReported, not deciding:")
    report(corpus, tuple(ARMS), rng, 15.0, 1.0)
    report(corpus, tuple(ARMS), rng, 5.0, 0.0)
    report(corpus, tuple(ARMS), rng, 5.0, 1.0)
    s1 = Corpus(read(s01, "S01"))
    print(
        f"\nS01 (same recordings, other table): kept codas {len(s1.rows)}, days {len(s1.days)}, "
        f"pairs of voices with an overlap {sum(p['certified'] for p in s1.pairs)}"
    )
    report(s1, ("ALL", "OVERLAP"), rng, 15.0, 0.0)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "controls":
        controls(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "score":
        score(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
