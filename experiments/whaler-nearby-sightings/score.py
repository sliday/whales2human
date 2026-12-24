"""Replay the registered T-1834 other-voyage comparison (stdlib only)."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
from itertools import product
from math import asin, cos, isfinite, radians, sin, sqrt
from pathlib import Path
from random import Random
from statistics import mean
from sys import argv
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json

DIGEST = "a7b23351d555c43bb43b784a42fae5785cdd9696beffc4633408d1cd891a2d70"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
SOURCES = {"Maury", "CoML"}
FIELDS = "BCDHIJMN"
EPOCH = date(1599, 12, 31)


@dataclass(frozen=True)
class Day:
    t: int
    segment: str
    voyage: str
    lat: float
    lon: float
    source: str
    sperm: bool
    strike: bool
    unnamed: bool
    other: bool

    @property
    def key(self):
        return self.t, self.voyage


@dataclass(frozen=True)
class Window:
    event: Day
    before: Day
    after: Day
    k: int

    def shift(self, endpoint):
        return int(getattr(self.after, endpoint)) - int(getattr(self.before, endpoint))


def workbook(path):
    """Return source rows in worksheet order after checking the pinned bytes."""
    if sha256(Path(path).read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S1834W file does not match the registered digest")
    with ZipFile(path) as archive:
        strings = [
            "".join(node.text or "" for node in s.iter(NS + "t"))
            for s in ET.fromstring(archive.read("xl/sharedStrings.xml"))
        ]
        with archive.open("xl/worksheets/sheet1.xml") as sheet:
            for _, element in ET.iterparse(sheet):
                if element.tag != NS + "row" or element.attrib["r"] == "1":
                    continue
                fields = {}
                for cell in element:
                    col = cell.attrib["r"][0]
                    value = cell.findtext(NS + "v")
                    if col in FIELDS and value is not None:
                        fields[col] = strings[int(value)] if cell.get("t") == "s" else value
                element.clear()
                yield fields


def load(path):
    grouped = defaultdict(list)
    encounters, strikes, audit = Counter(), Counter(), Counter()
    for row in workbook(path):
        segment = row["B"]
        voyage = segment.split(":")[0]
        encounters[voyage] += row["I"] != "NoEnc"
        strikes[voyage] += row["I"] == "Strike"
        t = float(row["H"])
        if t.is_integer():
            grouped[segment, int(t)].append(row)
        else:
            audit["nonintegral rows"] += 1

    days = {}
    duplicates = Counter((segment.split(":")[0], t) for segment, t in grouped)
    for (segment, t), rows in grouped.items():
        first = rows[0]
        voyage = segment.split(":")[0]
        if duplicates[voyage, t] > 1:
            audit["cross-segment duplicates"] += 1
            continue
        if len(rows) == 1 and (segment, t - 1) not in grouped and (segment, t + 1) not in grouped:
            audit["isolated single-row days"] += 1
            continue
        if first["M"] != "Unspecified":
            audit["ineligible activity"] += 1
            continue
        lat, lon = float(first["C"]), float(first["D"])
        if not (10 < lat < 50 and isfinite(lon) and -180 <= lon <= 180 and first["N"] in SOURCES):
            audit["out-of-scope position/source"] += 1
            continue
        species = {row["J"] for row in rows if row["I"] in {"Sight", "Strike"} and row.get("J")}
        strike = any(row["I"] == "Strike" and row.get("J") == "Sperm" for row in rows)
        day = Day(t, segment, voyage, lat, lon, first["N"], "Sperm" in species, strike,
                  bool(species & {"Whale", "Unk"}),
                  bool(species - {"Sperm", "Whale", "Unk", "NA", "NaN"}))
        days[day.key] = day
    omit = {v for v, n in encounters.items() if n >= 10 and not strikes[v]}
    audit.update({"raw segment-days": len(grouped), "covered days": len(days),
                  "sightings-only voyages": len(omit)})
    return days, omit, audit


def distance(a, b):
    p, q = radians(a.lat), radians(b.lat)
    h = sin((p - q) / 2) ** 2 + cos(p) * cos(q) * sin(radians(a.lon - b.lon) / 2) ** 2
    return 12734 * asin(sqrt(min(h, 1.0)))


def assign(days, events, audit):
    voyages_by_date = defaultdict(set)
    for t, voyage in days:
        voyages_by_date[t].add(voyage)
    edges = []
    for focal in events:
        for k in range(1, 8):
            early, late = focal.t - k, focal.t + k
            for voyage in (voyages_by_date[early] & voyages_by_date[late]) - {focal.voyage}:
                before, after = days[early, voyage], days[late, voyage]
                if (before.segment, before.source) != (after.segment, after.source):
                    continue
                left, right = distance(focal, before), distance(focal, after)
                if max(left, right) <= 250 and abs(left - right) <= 100:
                    key = k, left + right, abs(left - right), focal.t, focal.voyage, voyage
                    edges.append((key, Window(focal, before, after, k)))
    audit.update({
        "candidate windows": len(edges),
        "candidate focal days": len({w.event.key for _, w in edges}),
        "candidate focal voyages": len({w.event.voyage for _, w in edges}),
        "candidate receiver voyages": len({w.before.voyage for _, w in edges}),
    })
    used_focal, used_receiver = set(), set()
    chosen = []
    for _, window in sorted(edges, key=lambda edge: edge[0]):
        if window.event.key in used_focal or {window.before.key, window.after.key} & used_receiver:
            continue
        chosen.append(window)
        used_focal.add(window.event.key)
        used_receiver.update((window.before.key, window.after.key))
    return chosen


def match(windows):
    strata = defaultdict(list)
    for window in windows:
        strata[window.event.segment, window.event.source, window.before.source].append(window)
    edges = []
    for pool in strata.values():
        for strike, control in product((w for w in pool if w.event.strike),
                                       (w for w in pool if not w.event.strike)):
            gap = abs(strike.event.t - control.event.t)
            offset = abs(strike.k - control.k)
            if gap > 30 or offset > 2:
                continue
            km = distance(strike.event, control.event)
            if km <= 250:
                edges.append(((gap, km, offset, strike.event.t, control.event.t, strike.event.voyage),
                              (strike, control)))
    used, pairs = set(), []
    for _, (strike, control) in sorted(edges, key=lambda edge: edge[0]):
        if {strike.event.key, control.event.key} & used:
            continue
        used.update((strike.event.key, control.event.key))
        pairs.append((strike, control))
    return pairs


def year(window):
    return (EPOCH + timedelta(days=window.event.t)).year


def scores(pairs, metric=lambda w: w.shift("sperm")):
    per_voyage = defaultdict(list)
    for strike, control in pairs:
        per_voyage[strike.event.voyage].append(metric(strike) - metric(control))
    return {v: mean(vals) for v, vals in sorted(per_voyage.items())}


def summarize(pairs, metric=lambda w: w.shift("sperm")):
    estimates = scores(pairs, metric)
    return {"matches": len(pairs), "voyages": len(estimates),
            "score": mean(estimates.values()) if estimates else None}


def percentile(sorted_draws, p):
    rank = p * (len(sorted_draws) - 1)
    i = int(rank)
    return sorted_draws[i] + (rank - i) * (sorted_draws[i + 1] - sorted_draws[i])


def intervals(pairs):
    values = [s.shift("sperm") - c.shift("sperm") for s, c in pairs]
    focal = scores(pairs)
    counts = Counter(s.event.voyage for s, _ in pairs)
    weights = [1 / counts[s.event.voyage] for s, _ in pairs]
    years = [year(s) for s, _ in pairs]
    receivers = [sorted({s.before.voyage, c.before.voyage}) for s, c in pairs]
    bands = {}
    year_tail = []
    for name, blocks in (("focal", sorted(focal)), ("year", sorted(set(years))),
                         ("receiver", sorted({v for row in receivers for v in row}))):
        rng = Random(1834)
        draws = []
        for _ in range(10000):
            if name == "focal":
                draws.append(mean(focal[rng.choice(blocks)] for _ in blocks))
                continue
            if name == "year":
                draw = Counter(rng.choice(blocks) for _ in blocks)
                mult = [draw[y] for y in years]
            else:
                draw = {v: rng.expovariate(1) for v in blocks}
                mult = [draw[row[0]] if len(row) == 1 else draw[row[0]] * draw[row[1]]
                        for row in receivers]
            draw_weights = [w * m for w, m in zip(weights, mult)]
            draws.append(sum(w * d for w, d in zip(draw_weights, values)) / sum(draw_weights))
        draws.sort()
        bands[name] = [percentile(draws, p) for p in (.025, .975)]
        if name == "year":
            year_tail = [percentile(draws, p) for p in (.022, .028)]
    bands["envelope"] = [min(b[0] for b in bands.values()), max(b[1] for b in bands.values())]
    return bands, year_tail


def analyze(path):
    days, omit, audit = load(path)
    events = [d for d in days.values() if d.sperm and d.voyage not in omit]
    audit["excluded focal sightings"] = sum(d.sperm and d.voyage in omit for d in days.values())
    audit["eligible focal sightings"] = len(events)
    windows = assign(days, events, audit)
    pairs = match(windows)
    audit["assigned focal windows"] = len(windows)
    audit["assigned focal strikes"] = sum(w.event.strike for w in windows)
    audit["unmatched assigned windows"] = len(windows) - 2 * len(pairs)

    yset = sorted({year(s) for s, _ in pairs})
    voyages = sorted({v for pair in pairs for w in pair for v in (w.event.voyage, w.before.voyage)})
    exclusions = [
        summarize([p for p in pairs if all(v not in {w.event.voyage, w.before.voyage} for w in p)])["score"]
        for v in voyages
    ] + [summarize([p for p in pairs if year(p[0]) != y])["score"] for y in yset]
    loo = [s for s in exclusions if s is not None]

    def earlier(w):
        day = days.get((w.event.t - 2 * w.k, w.before.voyage))
        if day and (day.segment, day.source) == (w.before.segment, w.before.source):
            km = distance(w.event, day)
            if km <= 250 and abs(km - distance(w.event, w.before)) <= 100:
                return day
        return None

    def isolated(w):
        for t in range(w.event.t - w.k, w.event.t + w.k + 1):
            other = days.get((t, w.event.voyage))
            if t != w.event.t and other and other.sperm and distance(w.event, other) <= 250:
                return False
        return True

    primary = summarize(pairs)
    primary["years"] = len(yset)
    primary["receiver voyages"] = len({w.before.voyage for p in pairs for w in p})
    primary["pair contrast counts"] = {d: sum(s.shift("sperm") - c.shift("sperm") == d for s, c in pairs)
                                       for d in range(-2, 3)}
    primary["strike before/after reports"] = [sum(getattr(p[0], when).sperm for p in pairs)
                                              for when in ("before", "after")]
    primary["control before/after reports"] = [sum(getattr(p[1], when).sperm for p in pairs)
                                               for when in ("before", "after")]
    primary["equal-voyage strike/control shift"] = [
        mean(mean(w.shift("sperm") for w in (p[arm] for p in pairs) if w.event.voyage == v)
             for v in scores(pairs)) if pairs else None
        for arm in (0, 1)
    ]
    bands, year_tail = intervals(pairs) if pairs else ({}, [])
    primary["intervals"] = bands
    primary["post hoc year lower-tail check"] = year_tail
    primary["leave-one-out range"] = [min(loo), max(loo)] if loo else []
    primary["verdict"] = "inconclusive: support floor" if (
        primary["voyages"] < 12 or len(yset) < 4 or len(pairs) < 20
    ) else "inconclusive: uncertainty"
    if primary["verdict"] == "inconclusive: uncertainty":
        low, high = primary["intervals"]["envelope"]
        if primary["score"] <= -.15 and high < 0 and loo and max(loo) < 0:
            primary["verdict"] = "short-term recorded decline"
        elif low > -.15:
            primary["verdict"] = "decline of 0.15 excluded"

    extras = {
        "unnamed": summarize(pairs, lambda w: w.shift("unnamed")),
        "other named": summarize(pairs, lambda w: w.shift("other")),
        "pretrend": summarize([p for p in pairs if all(earlier(w) for w in p)],
                              lambda w: int(w.before.sperm) - int(earlier(w).sperm)),
        "isolated": summarize([p for p in pairs if all(isolated(w) for w in p)]),
    }
    for src in sorted(SOURCES):
        extras[f"focal {src}"] = summarize([p for p in pairs if p[0].event.source == src])
        extras[f"receiver {src}"] = summarize([p for p in pairs if p[0].before.source == src])
    return {"coverage": dict(audit), "primary": primary, "checks": extras}


if __name__ == "__main__":
    print(json.dumps(analyze(argv[1]), indent=2, sort_keys=True))
