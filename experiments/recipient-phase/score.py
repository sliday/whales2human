"""Signal-aligned retrospective versus prefix-only S06 phase audit."""
import csv, datetime as dt, hashlib, math, statistics, sys
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "behaviour-labels"
sys.path.insert(0, str(HERE))
import labels


RESTORED = {"sw15_091a", "sw15_091b", "sw15_100a", "sw16_133a"}


def position_index():
    starts, bouts = defaultdict(list), defaultdict(list)
    with (HERE / "bouts.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["tag"]
            starts[tag].append(int(row["start_s"]))
            bouts[tag].append((int(row["end_s"]), row["tag_position"]))
    return starts, bouts


def position_at(tag, second, starts, bouts):
    i = bisect_right(starts[tag], second) - 1
    if i < 0 or second >= bouts[tag][i][0]:
        return "unknown"
    return bouts[tag][i][1]


def report(name, rows):
    by_date, by_tag, by_position = defaultdict(list), defaultdict(list), defaultdict(list)
    transitions = Counter()
    digest = hashlib.sha256()
    for line, date, tag, full, prefix, position in rows:
        mismatch = full != prefix
        transitions[full, prefix] += 1
        by_date[date].append(mismatch)
        by_tag[tag].append(mismatch)
        by_position[position].append(mismatch)
        digest.update(f"{line}|{date}|{tag}|{full}|{prefix}|{position}\n".encode("ascii"))
    fields = lambda groups: "; ".join(f"{k}:{sum(v)}/{len(v)}" for k, v in sorted(groups.items()))
    encounters = []
    for date, flags in sorted(by_date.items()):
        if not encounters or (date - previous).days > 3:
            encounters.append([])
        encounters[-1].append(flags)
        previous = date
    pooled_enc = statistics.mean(sum(map(sum, enc))/sum(map(len, enc)) for enc in encounters)
    date_first = statistics.mean(statistics.mean(map(statistics.mean, enc)) for enc in encounters)
    mismatches = sum(v for (a, b), v in transitions.items() if a != b)
    print(name, "eligible", len(rows), "dates", len(by_date), "encounters", len(encounters))
    print("mismatches", mismatches, "rate", f"{mismatches/len(rows):.6f}")
    print("equal_date_rate", f"{statistics.mean(map(statistics.mean, by_date.values())):.6f}")
    print("event_pool_within_encounter_then_equal_encounters", f"{pooled_enc:.6f}")
    print("mean_date_rates_within_encounter_then_equal_encounters", f"{date_first:.6f}")
    print("transitions full_rows_then_prefix_columns")
    print("full/prefix", *labels.PHASE)
    for a in labels.PHASE:
        print(a, *(transitions[a, b] for b in labels.PHASE))
    print("date_mismatches", fields(by_date))
    print("encounter_mismatches", fields({
        i: [flag for day in enc for flag in day] for i, enc in enumerate(encounters, 1)
    }))
    print("tag_mismatches", fields(by_tag))
    print("position_mismatches", fields(by_position))
    print("ordered_row_sha256", digest.hexdigest())


def main(folder, retag):
    folder, retag = Path(folder), Path(retag)
    if hashlib.sha256(retag.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("retag.csv SHA-256 does not match the pinned S19A input")
    bounds = labels.TAGS
    pins = {name.split("prh")[0]: name for _, name in (
        line.split() for line in (HERE / "inputs.sha256").read_text().splitlines()
    )}
    starts, bouts = position_index()
    full_by_tag = {}
    raw_by_tag = {}
    prefix_by_cut = {}
    counts = Counter()
    rows = []
    with retag.open(newline="", encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            try:
                focal = float(r["Focal"])
            except (TypeError, ValueError):
                continue
            if focal != 0:
                continue
            counts["focal0"] += 1
            year = int(r["Date"][-4:])
            doy = int(r["Tag"][2:5])
            date = dt.date(year, 1, 1) + dt.timedelta(days=doy - 1)
            key = "sw" + str(year)[-2:] + "_" + r["Tag"][2:]
            if key not in bounds or key not in pins:
                counts["no_sensor"] += 1
                continue
            if not (folder / pins[key]).is_file():
                raise ValueError(f"Required S06 file missing: {pins[key]}")
            t = float(r["TsTo"])
            if not math.isfinite(t):
                counts["nonfinite"] += 1
                continue
            meta = bounds[key]
            on, off = int(meta["on_whale_s"]), int(meta["off_whale_s"])
            if t < on:
                counts["before_on_whale"] += 1
                continue
            if t >= off:
                counts["at_after_off_whale"] += 1
                continue
            q = math.floor(t)
            k = q - on
            if k < 1:
                counts["k_lt_1"] += 1
                continue
            if key not in full_by_tag:
                raw_by_tag[key] = labels.read(folder, key)
                raw, fs = raw_by_tag[key]
                full_by_tag[key] = labels.method_a(labels.clean(key, raw, fs))["phase"]
            full = full_by_tag[key]
            if k >= len(full):
                counts["unavailable"] += 1
                continue
            cache_key = (key, q)
            if cache_key not in prefix_by_cut:
                raw, fs = raw_by_tag[key]
                prefix = labels.method_a(labels.clean(key, raw, fs, until=q))["phase"]
                prefix_by_cut[cache_key] = int(prefix[-1]) if len(prefix) == k else None
            prefix_phase = prefix_by_cut[cache_key]
            if prefix_phase is None:
                counts["unavailable"] += 1
                continue
            a, b = labels.PHASE[int(full[k - 1])], labels.PHASE[prefix_phase]
            counts["eligible"] += 1
            rows.append((line, date, key, a, b, position_at(key, q - 1, starts, bouts)))
    original = [row for row in rows if row[2] not in RESTORED]
    restored = [row for row in rows if row[2] in RESTORED]
    report("original_17_files", original)
    report("restored_four_files", restored)
    report("corrected_21_files", rows)
    print("exclusions", " ".join(f"{k}={v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python -I experiments/recipient-phase/score.py S06_FOLDER RETAG_CSV")
    main(sys.argv[1], sys.argv[2])
