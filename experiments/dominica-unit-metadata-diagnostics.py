"""Audit ordering and Unit-label support on T-1982's retained date set."""
import csv
import datetime as dt
import hashlib
import math
import sys
from collections import Counter, defaultdict


def date_value(value):
    for fmt in ("%d/%m/%Y", "%d-%m-%Y"):
        try:
            return dt.datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            pass
    return None


def correlation(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))


def main(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    all_rows, retained = defaultdict(list), defaultdict(list)
    complete_ids, complete_clicks = [], []
    source_order_ids = []
    source_counts, source_rank = Counter(), {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for line, row in enumerate(csv.DictReader(f)):
            date = date_value(row.get("Date", ""))
            if date is None:
                continue
            source_rank[line] = source_counts[date]
            source_counts[date] += 1
            try:
                source_order_ids.append(int(row["codaNUM2018"]))
            except (TypeError, ValueError, KeyError):
                pass
            try:
                clicks = int(row["nClicks"])
                ident = int(row["codaNUM2018"])
            except (TypeError, ValueError):
                continue
            complete_ids.append(ident)
            complete_clicks.append(clicks)
            item = (line, clicks, ident, row.get("Unit", "").strip(), source_rank[line])
            all_rows[date].append(item)
            try:
                n = clicks
                duration = float(row["Duration"])
                gaps = [float(row["ICI" + str(j)]) for j in range(1, n)]
                good = bool(item[3]) and 5 <= n <= 10 and not row.get("CodaType", "").strip().endswith("-NOISE") and duration > 0 and math.isfinite(duration) and all(x > 0 and math.isfinite(x) for x in gaps)
            except (KeyError, TypeError, ValueError):
                good = False
            if good:
                retained[date].append(item)
    dates = sorted(retained)
    if len(dates) != 94:
        raise SystemExit("unexpected retained date support: " + str(len(dates)))
    click_monotone, retained_click_monotone, id_monotone = 0, 0, 0
    id_steps, id_rises = 0, 0
    rs, ns, raw_rs, raw_ns, retained_ix, retained_n, retained_ids = [], [], [], [], [], [], []
    single_units = 0
    for date in dates:
        raw = sorted(all_rows[date])
        keep = sorted(retained[date])
        click_monotone += all(a[1] <= b[1] for a, b in zip(raw, raw[1:]))
        retained_click_monotone += all(a[1] <= b[1] for a, b in zip(sorted(retained[date]), sorted(retained[date])[1:]))
        ids = [r[2] for r in raw]
        id_monotone += all(a <= b for a, b in zip(ids, ids[1:]))
        id_steps += len(ids) - 1
        id_rises += sum(a <= b for a, b in zip(ids, ids[1:]))
        raw_denom = max(1, source_counts[date] - 1)
        raw_rs.extend(r[4] / raw_denom for r in raw)
        raw_ns.extend(r[1] for r in raw)
        denom = max(1, len(keep) - 1)
        rs.extend(i / denom for i in range(len(keep)))
        retained_ix.extend(range(len(keep)))
        ns.extend(r[1] for r in keep)
        retained_n.extend(r[1] for r in keep)
        retained_ids.extend(r[2] for r in keep)
        single_units += len({r[3] for r in keep}) == 1
    print("input_sha256=" + h.hexdigest())
    print("retained_dates=" + str(len(dates)))
    print("source-order nClicks nondecreasing dates=%d/%d" % (click_monotone, len(dates)))
    print("retained-row nClicks nondecreasing dates=%d/%d" % (retained_click_monotone, len(dates)))
    print("source-order codaNUM nondecreasing dates=%d/%d" % (id_monotone, len(dates)))
    print("source-order codaNUM adjacent nondecreases=%d/%d" % (id_rises, id_steps))
    print("whole-file codaNUM adjacent nondecreases=%d/%d" % (sum(a <= b for a, b in zip(source_order_ids, source_order_ids[1:])), max(0, len(source_order_ids) - 1)))
    print("all-source codaNUM vs nClicks Pearson r=%.12f" % correlation(complete_ids, complete_clicks))
    print("retained-row fractional rank vs nClicks Pearson r=%.12f" % correlation(rs, ns))
    print("retained-row source-scope fractional rank vs nClicks Pearson r=%.12f" % correlation([r[4] / max(1, source_counts[d] - 1) for d in dates for r in sorted(retained[d])], retained_n))
    print("retained-row integer rank vs nClicks Pearson r=%.12f" % correlation(retained_ix, retained_n))
    print("retained-row codaNUM rank vs nClicks Pearson r=%.12f" % correlation(retained_ids, retained_n))
    print("source-row fractional rank vs nClicks Pearson r=%.12f" % correlation(raw_rs, raw_ns))
    print("retained dates with exactly one nonempty Unit=%d/%d" % (single_units, len(dates)))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I experiments/dominica-unit-metadata-diagnostics.py INPUT.csv")
    main(sys.argv[1])
