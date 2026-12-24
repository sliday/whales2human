"""Recount T-1085 from its written plan without reading its scorer."""

import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, pairwise
from math import exp, sqrt
from pathlib import Path
from statistics import median

import numpy as np
import xlrd

S = 10**22
S19 = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
CLIPS = {"sw140a": (2, 3, 15, 16), "sw140b": (11, 12, 13, 14, 25, 27), "sw143a": tuple(range(1, 10))}
EXTRA = (7, 8, 19, 21, 26, 28, 30, 31, 33, 36, 38)
S04_DATES = {"sw140a": "2018-05-20", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
COHORTS = ("S19A wearer", "S04 wearer", "S19A others")
EDGES = tuple(
    int(Fraction(x) * S) for x in ("0.2", "0.4", "0.6", "0.8", "1", "1.2", "1.4", "1.6", "2", "2.5", "3", "4", "6")
)
DELAYS = (0, 15 * S // 100, 3 * S // 10)
SHUFFLES = 4999
SEED = 1085
RIDGE = 0.01

type Voice = tuple[str, int] | None


@dataclass(slots=True)
class Coda:
    tag: str
    line: int
    focal: int | None
    start: int
    reach: int
    n: int
    gaps: tuple[int, ...]
    complete: bool
    ipi: Fraction | None
    voice: Voice = None
    clip: int = 0
    flagged: bool = False
    cluster: int = -1


@dataclass(frozen=True, slots=True)
class Silence:
    row: Coda
    length: int
    event: bool


@dataclass(slots=True)
class Context:
    cohort: int
    tag: str
    day: str
    silences: dict[Voice, list[Silence]]
    own: dict[Voice, list[int]]
    third: list[int]
    cues: list[Coda]


def ticks(x: Fraction) -> int:
    value = x * S
    if value.denominator != 1:
        raise ValueError(f"Time outside exact grid: {x}")
    return value.numerator


def checked(path: Path, expected: str) -> bytes:
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Input hash mismatch: {path.name}")
    return data


def csv_rows(data: bytes) -> csv.DictReader:
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def load_s19(root: Path) -> tuple[list[Coda], dict[str, str]]:
    dates = {}
    for r in csv_rows(checked(root / S01, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")):
        d, m, y = map(int, r["Date"].strip().replace("-", "/").split("/"))
        dates[r["codaNUM2018"].strip()] = f"{y:04d}-{m:02d}-{d:02d}"
    votes: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    rows = []
    for line, r in enumerate(
        csv_rows(checked(root / S19, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")), 2
    ):
        tag, key = r["Tag"].strip(), r["codaNUM2018"].strip()
        if key in dates:
            votes[tag][dates[key]] += 1
        start, n = ticks(Fraction(r["TsTo"])), int(r["nClicks"])
        gaps = tuple(ticks(Fraction(r[f"ICI{i}"].strip() or "0")) for i in range(1, min(n, 41)))
        known = next((i for i, g in enumerate(gaps) if g <= 0), len(gaps))
        valid = [v for i in range(1, 41) if 0 < (v := Fraction(r[f"IPI{i}"].strip() or "0")) != 65535]
        focal = int(Fraction(r["Focal"])) if r["Focal"].strip() else None
        voice = (r["REC"], int(r["Whale"])) if focal == 0 else None
        rows.append(
            Coda(
                tag,
                line,
                focal,
                start,
                start + sum(gaps[:known]),
                n,
                gaps,
                n <= 40 and known == n - 1,
                median(valid) if valid else None,
                voice,
            )
        )
    joined = {t: min(v, key=lambda day: (-v[day], day)) for t, v in votes.items()}
    assert all(joined[t].startswith("2016-") for t in ("sw115b", "sw133b", "sw134a"))
    return rows, joined


def load_s04(root: Path) -> list[Coda]:
    # S04 clip loading and the wearer-silence rules below are adapted from catch_up_check.py.
    def manifest(name: str) -> dict[str, str]:
        return {
            path: digest
            for digest, path in (line.split() for line in Path(__file__).with_name(name).read_text().splitlines())
        }

    main, replacement = manifest("inputs.sha256"), manifest("sensor-shape.sha256")
    rows = []
    for tag, clips in CLIPS.items():
        for clip in sorted((*clips, *EXTRA) if tag == "sw140b" else clips):
            name = f"{tag}_Coda_{clip}.xls"
            path = f"S04/{name}"
            digest = replacement[name] if tag == "sw140b" and clip in (19, 21, 26) else main[path]
            sheet = xlrd.open_workbook(file_contents=checked(root / path, digest)).sheet_by_index(0)
            for cells in sheet.get_rows():
                clicks = [
                    ticks(round(Fraction(repr(c.value)), 12)) + clip * 10000 * S
                    for c in cells[4:]
                    if c.ctype == xlrd.XL_CELL_NUMBER
                ]
                if len(clicks) < 2:
                    continue
                both = tuple(b - a for a, b in pairwise(clicks))
                n = len(clicks)
                known = next((i + 1 for i, g in enumerate(both) if g <= 0), n)
                value = cells[1].value
                focal = int(value) if value in (0, 1, "0", "1") else None
                rows.append(
                    Coda(
                        tag,
                        len(rows) + 1,
                        focal,
                        clicks[0],
                        clicks[known - 1],
                        n,
                        both,
                        n <= 40 and known == n,
                        None,
                        clip=clip,
                    )
                )
    return rows


def duplicates(rows: list[Coda], dates: dict[str, str]) -> None:
    groups: dict[tuple[str, int], list[Coda]] = defaultdict(list)
    for c in rows:
        groups[dates[c.tag], c.n].append(c)
    for group in groups.values():
        for a, b in combinations(group, 2):
            if (
                a.tag != b.tag
                and (a.focal == 1 or b.focal == 1)
                and all(abs(x - y) <= S // 500 for x, y in zip(a.gaps, b.gaps, strict=True))
            ):
                a.flagged = b.flagged = True


def tag_rows(rows: list[Coda], *, s04: bool = False) -> dict[str, list[Coda]]:
    out: dict[str, list[Coda]] = defaultdict(list)
    for c in rows:
        if not s04 or c.clip in CLIPS[c.tag]:
            out[c.tag].append(c)
    return {tag: sorted(rs, key=lambda c: (c.start, c.line)) for tag, rs in sorted(out.items())}


def make_contexts(
    data: dict[str, list[Coda]], dates: dict[str, str], cohort: int, *, clear: bool = False
) -> list[Context]:
    # Other-voice endpoint and target precedence are adapted from other_shortage_check.py.
    results = []
    for tag, rows in data.items():
        ends = []
        for c in rows:
            if not ends or c.start > ends[-1] + 30 * S:
                ends.append(c.reach)
            else:
                ends[-1] = max(ends[-1], c.reach)
            c.cluster = len(ends) - 1
        wearer = [c for c in rows if c.focal == 1]
        if not wearer:
            continue
        other = [c for c in rows if c.focal == 0]
        if clear:
            ipis = [c.ipi for c in wearer if not c.flagged and c.ipi is not None]
            centre = median(ipis) if len(ipis) >= 10 else None
            admitted = [c for c in other if centre is not None and c.ipi is not None and abs(c.ipi - centre) > S19_BAND]
        else:
            admitted = other
        others_listen = cohort == 2
        targets: dict[Voice, list[Coda]] = defaultdict(list)
        for c in admitted if others_listen else wearer:
            targets[c.voice].append(c)
        callers = wearer if others_listen else other
        span = (3 if others_listen else 7) * S
        blocked = sorted(c.reach for c in callers if not c.complete)
        flags = [c for c in rows if c.flagged]
        flag_starts = [c.start for c in flags]
        flag_reaches = []
        for c in flags:
            flag_reaches.append(max(c.reach, flag_reaches[-1]) if flag_reaches else c.reach)
        silences: dict[Voice, list[Silence]] = defaultdict(list)
        for voice, codas in targets.items():
            for i, c in enumerate(codas):
                e = c.reach
                if not c.complete or c.flagged:
                    continue
                target = codas[i + 1] if i + 1 < len(codas) else None
                if target and target.start <= e:
                    continue
                f = bisect_right(flag_starts, e)
                if f and flag_reaches[f - 1] >= e - 60 * S:
                    continue
                b = bisect_right(blocked, e)
                if b and (e < blocked[b - 1] + span or (not others_listen and e == blocked[b - 1] + span)):
                    continue
                stop = min(ends[c.cluster], e + 60 * S)
                event = bool(target and c.cluster == target.cluster and target.start <= stop)
                if event:
                    stop = target.start
                if b < len(blocked) and (blocked[b] < stop or (cohort != 0 and blocked[b] == stop)):
                    stop, event = blocked[b], False
                if f < len(flags) and (flag_starts[f] < stop or (not others_listen and flag_starts[f] == stop)):
                    stop, event = flag_starts[f], False
                if others_listen and target and target.flagged and target.start <= stop:
                    continue
                if stop > e:
                    silences[voice].append(Silence(c, stop - e, event))
        if silences:
            cues = (
                [c for c in wearer if c.complete and not c.flagged]
                if others_listen
                else [c for c in admitted if c.complete]
            )
            own = {v: [c.start for c in cs if not c.flagged] for v, cs in targets.items()}
            third = [c.start for c in admitted if not c.flagged] if others_listen else []
            results.append(Context(cohort, tag, dates[tag], silences, own, third, cues))
    return results


S19_BAND = Fraction(".10")


def repeat_labels(data: dict[str, list[Coda]]) -> int:
    total = 0
    for rows in data.values():
        previous: dict[Voice, Coda] = {}
        for c in rows:
            if c.flagged or c.focal is None:
                continue
            if (prior := previous.get(c.voice)) and 0 <= c.start - prior.start <= EDGES[7]:
                total += 1
            previous[c.voice] = c
    return total


@dataclass(slots=True)
class RiskBlock:
    cohort: int
    day: str
    x: np.ndarray
    bounds: np.ndarray
    sizes: np.ndarray
    counts: np.ndarray
    events: np.ndarray
    offset: int

    @property
    def stop(self) -> int:
        return self.offset + len(self.x)


@dataclass(slots=True)
class Exposure:
    lags: list[int]
    indices: np.ndarray

    def ranges(self, duration: int) -> list[tuple[int, int]]:
        endpoints = [bisect_right(self.lags, duration + delay) for delay in DELAYS]
        minimum = bisect_right(self.lags, EDGES[7])
        return [(0, upper) for upper in endpoints] + [
            (max(minimum, lower), max(minimum, bisect_right(self.lags, duration + delay + 2 * S)))
            for lower, delay in zip(endpoints, DELAYS, strict=True)
        ]


@dataclass(slots=True)
class Analysis:
    blocks: list[RiskBlock]
    exposure: list[Exposure]
    durations: list[int]
    click_counts: list[int]
    cue_blocks: list[list[int]]
    cue_cohorts: list[int]
    row_counts: list[int]
    n_rows: int


def compile_risks(contexts: list[Context], *, join_blocks: bool = False) -> Analysis:
    durations, clicks, cue_blocks, cue_cohorts = [], [], [], []
    locations: dict[tuple[int, str], list[int]] = {}
    lengths: dict[tuple[int, str], list[float]] = {}
    total = sum(len(c.cues) for c in contexts)
    overall = sum(r.reach - r.start for c in contexts for r in c.cues) / total / S
    for c in contexts:
        key = c.cohort, c.tag
        n = len(c.cues)
        durations_here = [r.reach - r.start for r in c.cues]
        groups: dict[int, list[int]] = defaultdict(list)
        m = max(1, round(n / 10))
        pos = len(durations)
        ids = list(range(pos, pos + n))
        for i, k in enumerate(ids):
            g = i * m // n
            groups[g // 2 if join_blocks else g].append(k)
        durations.extend(durations_here)
        clicks.extend(r.n for r in c.cues)
        cue_blocks.extend(groups.values())
        cue_cohorts.extend([c.cohort] * len(groups))
        centred = [0.0] * n
        for members in groups.values():
            mean = sum(durations[k] for k in members) / len(members) / S - overall
            for k in members:
                centred[k - pos] = mean
        locations[key], lengths[key] = ids, centred

    partitions: dict[tuple[int, str], list[Context]] = defaultdict(list)
    for c in contexts:
        partitions[c.cohort, c.day].append(c)
    marks: list[list[tuple[int, int]]] = [[] for _ in durations]
    blocks, offset = [], 0
    row_counts = [0] * len(COHORTS)
    hot = np.eye(len(EDGES) + 1, len(EDGES)).tolist()
    for (cohort, day), tags in sorted(partitions.items()):
        rows, sizes, counts, events = [], [], [], []
        for context in tags:
            key = context.cohort, context.tag
            starts = [c.start for c in context.cues]
            third = context.third
            log_count = np.log1p(
                np.arange(1 + max(len(starts), len(third), *(len(cs) for cs in context.own.values())))
            ).tolist()
            count = bisect_right
            for voice, silences in context.silences.items():
                own = context.own[voice]
                for elapsed in sorted({s.length for s in silences if s.event}):
                    first, count_events = len(rows), 0
                    for s in silences:
                        if s.length < elapsed:
                            continue
                        t = s.row.reach + elapsed
                        left = t - 60 * S
                        p = count(starts, t) - 1
                        cue_active = p >= 0 and (lag := t - starts[p]) <= EDGES[-1]
                        band = bisect_left(EDGES, lag) if cue_active else len(EDGES)
                        row = list(hot[band])
                        own_t, own_old = count(own, t), count(own, left)
                        run_old = count(starts, t - 4 * S) - count(starts, left)
                        # own starts strictly before t: a start at t is what the model predicts
                        row.extend((log_count[run_old], log_count[count(own, t - 1) - own_old]))
                        if cohort == 2:
                            third_t = count(third, t)
                            n_third = third_t - count(third, left) - (own_t - own_old)
                            recent = third_t - count(third, t - S) - (own_t - count(own, t - S))
                            row.extend((recent > 0, log_count[n_third]))
                        else:
                            row.extend((0.0, 0.0))
                        k = len(rows)
                        if cue_active:
                            marks[locations[key][p]].append((lag, offset + k))
                            mean = lengths[key][p]
                            row.extend(
                                (
                                    mean if lag > 0 else 0.0,
                                    mean if 0 < lag <= EDGES[2] else 0.0,
                                    mean if EDGES[2] < lag <= EDGES[5] else 0.0,
                                    mean if EDGES[5] < lag <= EDGES[8] else 0.0,
                                )
                            )
                        else:
                            row.extend((0.0, 0.0, 0.0, 0.0))
                        if s.event and s.length == elapsed:
                            events.append(k)
                            count_events += 1
                        rows.append(row)
                    size = len(rows) - first
                    sizes.append(size)
                    counts.append(count_events)
                    row_counts[cohort] += size * count_events
        if sizes:
            sizes = np.asarray(sizes)
            blocks.append(
                RiskBlock(
                    cohort,
                    day,
                    np.asarray(rows, dtype=float),
                    np.r_[0, sizes.cumsum()[:-1]],
                    sizes,
                    np.asarray(counts),
                    np.asarray(events),
                    offset,
                )
            )
            offset += len(rows)
    indexed = []
    for cue in marks:
        cue.sort()
        indexed.append(Exposure([lag for lag, _ in cue], np.array([i for _, i in cue], dtype=int)))
    return Analysis(blocks, indexed, durations, clicks, cue_blocks, cue_cohorts, row_counts, offset)


@dataclass(slots=True)
class FitBlock:
    risk: RiskBlock
    x: np.ndarray
    target: np.ndarray


def fit_data(blocks: list[RiskBlock], state: np.ndarray | None = None) -> list[FitBlock]:
    result = []
    for d in blocks:
        x = d.x if state is None else np.column_stack((d.x, state[d.offset : d.stop]))
        result.append(FitBlock(d, x, x[d.events].sum(axis=0)))
    return result


def mean_weights(d: RiskBlock, eta: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    peak = np.maximum.reduceat(eta, d.bounds)
    weights = np.exp(eta - np.repeat(peak, d.sizes))
    totals = np.add.reduceat(weights, d.bounds)
    return weights / np.repeat(totals, d.sizes), peak + np.log(totals)


def fit(data: list[FitBlock], initial: np.ndarray | None = None) -> np.ndarray:
    width = data[0].x.shape[1]
    beta = initial.copy() if initial is not None else np.zeros(width)
    for _ in range(100):
        gradient = -RIDGE * beta
        information = np.eye(width) * RIDGE
        value = -RIDGE * (beta @ beta) / 2
        for b in data:
            x, d = b.x, b.risk
            weights, norm = mean_weights(d, x @ beta)
            mean = np.add.reduceat(weights[:, None] * x, d.bounds, axis=0)
            gradient += b.target - d.counts @ mean
            w = weights * np.repeat(d.counts, d.sizes)
            information += x.T @ (w[:, None] * x) - mean.T @ (d.counts[:, None] * mean)
            value += b.target @ beta - d.counts @ norm
        step = np.linalg.solve(information, gradient)
        if np.max(np.abs(step)) < 1e-9:
            return beta + step
        alpha = 1.0
        while alpha > 1e-6:
            guess = beta + alpha * step
            trial = -RIDGE * (guess @ guess) / 2
            for b in data:
                d = b.risk
                _, norm = mean_weights(d, b.x @ guess)
                trial += b.target @ guess - d.counts @ norm
            if trial >= value - 1e-10:
                beta = guess
                break
            alpha /= 2
        else:
            raise RuntimeError("No improving Cox step")
    raise RuntimeError("Cox fit did not converge")


def sample_tables(
    a: Analysis, cuts: list[tuple[str, Callable[[RiskBlock], bool]]]
) -> tuple[np.ndarray, np.ndarray, list[np.ndarray], np.ndarray]:
    width = len(cuts)
    observed, expected = np.zeros((2, 3, width)), np.zeros((2, 3, width))
    totals = np.zeros((a.n_rows, width))
    event = np.zeros((a.n_rows, width))
    pooled_beta = None
    for i, (_, use) in enumerate(cuts):
        blocks = [b for b in a.blocks if use(b)]
        beta = fit(fit_data(blocks))
        if i == 0:
            pooled_beta = beta
        for b in blocks:
            weights, _ = mean_weights(b, b.x @ beta)
            totals[b.offset : b.stop, i] = weights * np.repeat(b.counts, b.sizes)
            event[b.offset + b.events, i] = 1
    signed_tables = []
    for group in a.cue_blocks:
        table = np.zeros((len(group), len(group), 6, width))
        for i, cue in enumerate(group):
            e = a.exposure[cue]
            if not len(e.indices):
                continue
            o = np.vstack((np.zeros(width), np.cumsum(event[e.indices], axis=0)))
            x = np.vstack((np.zeros(width), np.cumsum(totals[e.indices], axis=0)))
            for j, src in enumerate(group):
                for k, (lo, hi) in enumerate(e.ranges(a.durations[src])):
                    actual, expect = o[hi] - o[lo], x[hi] - x[lo]
                    table[i, j, k] = actual - expect
                    if i == j:
                        observed[k // 3, k % 3] += actual
                        expected[k // 3, k % 3] += expect
        signed_tables.append(table)
    assert pooled_beta is not None
    return observed, expected, signed_tables, pooled_beta


def shuffled(a: Analysis, tables: list[np.ndarray], cut_count: int, *, by_clicks: bool = False) -> np.ndarray:
    rng = np.random.default_rng(SEED)
    out = np.zeros((SHUFFLES, 6, cut_count))
    for group, table in zip(a.cue_blocks, tables, strict=True):
        buckets: dict[int, list[int]] = defaultdict(list)
        for i, c in enumerate(group):
            buckets[a.click_counts[c] if by_clicks else 0].append(i)
        for rows in buckets.values():
            if not table[rows].any():
                continue
            if len(rows) == 1:
                out += table[rows[0], rows[0]]
                continue
            choices = rng.permuted(np.broadcast_to(rows, (SHUFFLES, len(rows))), axis=1)
            out += table[np.asarray(rows), choices].sum(axis=1)
    return out.reshape(SHUFFLES, 2, 3, cut_count)


@dataclass(slots=True)
class Results:
    z: np.ndarray
    selected: np.ndarray
    p: np.ndarray
    sd: np.ndarray


def report(
    a: Analysis, cuts: list[tuple[str, Callable[[RiskBlock], bool]]], *, by_clicks: bool = False
) -> tuple[Results, np.ndarray]:
    observed, expected, tables, beta = sample_tables(a, cuts)
    excess = observed - expected
    sims = shuffled(a, tables, len(cuts), by_clicks=by_clicks)
    mu, sd = sims.mean(axis=0), sims.std(axis=0)
    z = np.divide(excess - mu, sd, out=np.zeros_like(excess), where=sd > 1e-12)
    null_z = np.divide(sims - mu, sd, out=np.zeros_like(sims), where=sd > 1e-12)
    chosen = np.argmax(abs(z), axis=1)
    threshold = np.take_along_axis(abs(z), chosen[:, None, :], axis=1)[:, 0, :]
    p = (1 + (np.amax(abs(null_z), axis=2) >= threshold - 1e-10).sum(axis=0)) / (SHUFFLES + 1)
    for i, (name, _) in enumerate(cuts):
        print(name)
        for j, edge in enumerate(("end", "release")):
            for k, delay in enumerate(DELAYS):
                print(
                    f"  {edge} delay={delay / S:.2f} O={observed[j, k, i]:.0f} E={expected[j, k, i]:.6f} "
                    f"excess={excess[j, k, i]:+.6f} z={z[j, k, i]:+.6f}"
                )
            print(f"  {edge} chosen={DELAYS[chosen[j, i]] / S:.2f} p={p[j, i]:.4f}")
    return Results(z, chosen, p, sd), beta


def state(a: Analysis, k: int) -> np.ndarray:
    values = np.zeros(a.n_rows, dtype=bool)
    for d, e in zip(a.durations, a.exposure, strict=True):
        lo, hi = e.ranges(d)[k]
        values[e.indices[lo:hi]] = True
    return values


def interval(value: float, omitted: list[float]) -> tuple[float, float]:
    n = len(omitted)
    x = np.array(omitted)
    se = sqrt((n - 1) / n * np.sum((x - x.mean()) ** 2))
    return exp(value - 1.96 * se), exp(value + 1.96 * se)


def hazard_ratios(a: Analysis, base: np.ndarray) -> list[tuple[float, float, float]]:
    days = sorted({b.day for b in a.blocks})
    print(f"Pooled HRs; jackknife dates={len(days)}")
    results = []
    for k in range(6):
        data = fit_data(a.blocks, state(a, k))
        beta = fit(data, np.r_[base, 0.0])
        deleted = [fit([b for b in data if b.risk.day != day], beta)[-1] for day in days]
        low, high = interval(beta[-1], deleted)
        row = exp(beta[-1]), low, high
        results.append(row)
        edge = "end" if k < 3 else "release"
        print(f"  {edge} delay={DELAYS[k % 3] / S:.2f} HR={row[0]:.6f} CI=[{low:.6f}, {high:.6f}]")
        if len(days) != 14:
            l14, h14 = interval(
                beta[-1], [v for day, v in zip(days, deleted, strict=True) if not day.startswith("2018-")]
            )
            print(f"    2014–2016 deletions only: CI=[{l14:.6f}, {h14:.6f}]")
    return results


def counts(a: Analysis, contexts: list[Context]) -> None:
    for i, name in enumerate(COHORTS):
        silences = [s for c in contexts if c.cohort == i for group in c.silences.values() for s in group]
        groups = [
            np.array([a.durations[k] / S for k in group])
            for j, group in zip(a.cue_cohorts, a.cue_blocks, strict=True)
            if j == i
        ]
        values = np.concatenate(groups)
        residuals = np.concatenate([g - g.mean() for g in groups])
        print(
            f"{name}: silences={len(silences)} starts={sum(s.event for s in silences)} risk_rows={a.row_counts[i]} "
            f"cue_codas={len(values)} blocks={len(groups)} duration_sd={values.std():.6f} within_block_sd={residuals.std():.6f}"
        )


def reading(r: Results, hrs: list[tuple[float, float, float]]) -> str:
    def holds(edge: int, sign: int) -> bool:
        return r.p[edge, 0] <= 0.05 and bool(np.all(sign * r.z[edge, r.selected[edge, 0], :4] > 0))

    if holds(0, 1):
        return "joining and holding back follow the coda’s end" if holds(1, -1) else "joining follows the coda’s end"
    if holds(0, -1):
        return "caller mix-ups or missed overlaps dominate"
    if r.p[0, 0] > 0.05 and all(hi < 1.9 for _, _, hi in hrs[:3]):
        return "the coda’s start is enough"
    return "undetermined"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    root = parser.parse_args().data_dir
    rs19, dates = load_s19(root)
    rs04 = load_s04(root)
    duplicates(rs19, dates)
    duplicates(rs04, S04_DATES)
    data19, data04 = tag_rows(rs19), tag_rows(rs04, s04=True)
    contexts = make_contexts(data19, dates, 0) + make_contexts(data04, S04_DATES, 1) + make_contexts(data19, dates, 2)
    for i, target in enumerate(((1002, 959), (244, 234), (1774, 1617))):
        ss = [s for c in contexts if c.cohort == i for group in c.silences.values() for s in group]
        if (len(ss), sum(s.event for s in ss)) != target:
            raise SystemExit(f"failed cohort {COHORTS[i]}: {(len(ss), sum(s.event for s in ss))} != {target}")
    a = compile_risks(contexts)
    counts(a, contexts)
    by_date: dict[str, int] = defaultdict(int)
    for b in a.blocks:
        by_date[b.day] += len(b.events)
    busiest = max(sorted(by_date), key=by_date.__getitem__)
    print(f"busiest_date={busiest} starts={by_date[busiest]} shuffles={SHUFFLES} seed={SEED}")
    main_cuts = [
        ("pooled", lambda _: True),
        ("wearer listens", lambda b: b.cohort != 2),
        ("others listen", lambda b: b.cohort == 2),
        (f"without {busiest}", lambda b: b.day != busiest),
    ]
    extra = [(f"{name} alone", lambda b, i=i: b.cohort == i) for i, name in enumerate(COHORTS[:2])]
    res, base = report(a, main_cuts + extra)
    hrs = hazard_ratios(a, base)
    repeats = repeat_labels(data19)
    chosen = res.selected[0, 0]
    adjusted = res.z[0, chosen, 0] - repeats / res.sd[0, chosen, 0]
    print(f"same_label_1.6s={repeats} charged_end_z={adjusted:+.6f} delay={DELAYS[chosen] / S:.2f}")
    print(f"Reading: {reading(res, hrs)}")
    if adjusted < 1.96 and reading(res, hrs).startswith("joining"):
        print("Merged labels could explain the result.")
    clear = make_contexts(data19, dates, 0, clear=True) + make_contexts(data19, dates, 2, clear=True)
    print("Reported only: clear IPIs, S19A")
    report(compile_risks(clear), [main_cuts[0]])
    print("Reported only: neighbouring blocks joined")
    report(compile_risks(contexts, join_blocks=True), [main_cuts[0]])
    print("Reported only: shuffles by block and click count")
    report(a, [main_cuts[0]], by_clicks=True)


if __name__ == "__main__":
    main()
