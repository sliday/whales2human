#!/usr/bin/env python3
"""Independent quadratic recount of the frozen S19A discordance contrast."""
import csv
import datetime
import hashlib
import json
import math
import random
import statistics
import unicodedata
from collections import defaultdict
from pathlib import Path
import argparse

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTHS = {"ינואר":"01","פברואר":"02","מרץ":"03","אפריל":"04","מאי":"05","יוני":"06","יולי":"07","אוגוסט":"08","ספטמבר":"09","אוקטובר":"10","נובמבר":"11","דצמבר":"12"}
EMPTY = {"", "noise", "-noise", "i", "na", "#n/a"}


def parse_day(s):
    for h, m in MONTHS.items():
        s = s.replace(h, m)
    x = s.strip().split("-")
    if len(x) == 3 and len(x[2]) == 4:
        x = [x[2], x[1], x[0]]
        s = "-".join((x[0], x[1].zfill(2), x[2].zfill(2)))
    return datetime.date.fromisoformat(s).isoformat()


def val(s):
    try:
        n = float(s.strip())
        return n if math.isfinite(n) else None
    except (ValueError, AttributeError):
        return None


def typ(s):
    t = unicodedata.normalize("NFC", (s or "").strip()).lower()
    return None if t in EMPTY else t


def pct(v, p):
    a = sorted(v)
    z = (len(a) - 1) * p
    i = int(z)
    j = min(i + 1, len(a) - 1)
    return a[i] + (a[j] - a[i]) * (z - i)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--retagged", type=Path, required=True)
    fpath = p.parse_args().retagged
    sha = hashlib.sha256(fpath.read_bytes()).hexdigest()
    if sha != SHA:
        raise SystemExit("input SHA mismatch: " + sha)
    streams = defaultdict(list)
    with fpath.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            t = val(r.get("TsTo", ""))
            n = val(r.get("nClicks", ""))
            a, b = typ(r.get("guy_coda_type")), typ(r.get("decision_tree_coda_type"))
            if t is None:
                continue
            try:
                day = parse_day(r.get("Date", "").strip())
            except ValueError:
                continue
            tag, rec = r.get("Tag", "").strip(), r.get("REC", "").strip()
            if tag and rec:
                streams[(tag, day, rec)].append((t, int(n) if n is not None and n.is_integer() and n >= 2 else None, a, b))

    buckets = defaultdict(lambda: [0, 0, 0, 0])
    zero_span_rows = 0
    for stream, rows in streams.items():
        lo, hi = min(x[0] for x in rows), max(x[0] for x in rows)
        if lo == hi:
            zero_span_rows += len(rows)
            continue
        ds = []
        for i, (t, _, _, _) in enumerate(rows):
            ds.append(sum(1 for j, (u, _, _, _) in enumerate(rows) if i != j and abs(u - t) <= 60.0))
        med = statistics.median(ds)
        for (t, n, human, tree), den in zip(rows, ds):
            if n is None or human is None or tree is None:
                continue
            side = int(den > med)
            dec = min(9, int(10 * (t - lo) / (hi - lo)))
            c = buckets[(stream, human, n, dec)]
            c[2 * side] += int(human != tree)
            c[2 * side + 1] += 1

    record_diffs = defaultdict(list)
    used_cells = zero_cells = matched_rows = low_bad = low_rows = high_bad = high_rows = 0
    for key, (lb, ln, hb, hn) in buckets.items():
        if hn and ln:
            record_diffs[key[0]].append(hb / hn - lb / ln)
            used_cells += 1
            zero_cells += hb * ln == lb * hn
            low_bad += lb
            low_rows += ln
            high_bad += hb
            high_rows += hn
            matched_rows += ln + hn
    dates = defaultdict(list)
    for (tag, day, rec), ds in record_diffs.items():
        dates[day].append(statistics.mean(ds))
    by_date = {d: statistics.mean(v) for d, v in dates.items()}
    keys = sorted(by_date)
    scores = [by_date[k] for k in keys]
    est = statistics.mean(scores) if scores else None
    rr = random.Random(62023)
    boots = [statistics.mean(rr.choices(scores, k=len(scores))) for _ in range(9999)] if scores else []
    leave = [statistics.mean(by_date[d] for d in keys if d != omit) for omit in keys if len(keys) > 1]
    print(json.dumps({
        "input_sha256": sha,
        "records_total": len(streams),
        "rows_excluded_for_zero_span_records": zero_span_rows,
        "date_weighted_high_minus_low_disagreement": est,
        "matched_cells": used_cells,
        "zero_contrast_cells": zero_cells,
        "matched_rows": matched_rows,
        "low_density_discordant_rows": low_bad,
        "low_density_matched_rows": low_rows,
        "high_density_discordant_rows": high_bad,
        "high_density_matched_rows": high_rows,
        "matched_records": len(record_diffs),
        "contributing_dates": len(keys),
        "zero_contrast_dates": sum(x == 0.0 for x in scores),
        "bootstrap_95_percentile_interval": [pct(boots, .025), pct(boots, .975)] if boots else None,
        "leave_one_date_out_range": [min(leave), max(leave)] if leave else None,
        "ordered_date_group_contrasts": [{"date_group": "D%02d" % (i + 1), "difference": round(by_date[d], 12)} for i, d in enumerate(keys)],
    }, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
