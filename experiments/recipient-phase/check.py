"""Independent source-row recount for the recipient phase audit."""
import csv, datetime as dt, hashlib, math, sys
from collections import Counter, defaultdict
from statistics import mean
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "behaviour-labels"))
import labels

folder, csvfile = Path(sys.argv[1]), Path(sys.argv[2])
if hashlib.sha256(csvfile.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    raise ValueError("retag.csv SHA-256 does not match the pinned S19A input")
manifest = {line.split()[1]: line.split()[0] for line in (Path(__file__).resolve().parents[1] / "behaviour-labels" / "inputs.sha256").read_text().splitlines()}
positions = {}
with (labels.HERE / "bouts.csv").open(newline="") as stream:
    for row in csv.DictReader(stream):
        seconds = range(int(row["start_s"]), int(row["end_s"]))
        positions.update(((row["tag"], second), row["tag_position"]) for second in seconds)

locators = []
for line, row in enumerate(csv.DictReader(csvfile.open(encoding="utf-8-sig", newline="")), 2):
    try:
        if float(row["Focal"]) != 0:
            continue
        onset = float(row["TsTo"])
        year = int(row["Date"][-4:])
    except (ValueError, TypeError):
        continue
    day = int(row["Tag"][2:5])
    date = dt.date(year, 1, 1) + dt.timedelta(days=day - 1)
    tag = f"sw{year % 100:02}_{row['Tag'][2:]}"
    name = next((n for n in manifest if n.startswith(tag)), None)
    if name is None:
        continue
    if not (folder / name).is_file():
        raise ValueError(f"Required S06 file missing: {name}")
    locators.append((line, date, tag, onset))

bounds = labels.TAGS
raws, full, prefix_cache = {}, {}, {}
seen = Counter()
rows = []
for line, date, tag, onset in locators:
    m = bounds[tag]
    a, b = int(m["on_whale_s"]), int(m["off_whale_s"])
    if not math.isfinite(onset) or onset < a or onset >= b:
        seen["outside_bounds"] += 1
        continue
    stop = math.floor(onset)
    j = stop - a
    if j < 1:
        seen["too_early_for_previous_second"] += 1
        continue
    if tag not in raws:
        raws[tag] = labels.read(folder, tag)
        x, fs = raws[tag]
        full[tag] = labels.method_a(labels.clean(tag, x, fs))["phase"]
    x, fs = raws[tag]
    whole = full[tag]
    if j >= len(whole):
        seen["outside_array"] += 1
        continue
    key = (tag, stop)
    if key not in prefix_cache:
        past = labels.method_a(labels.clean(tag, x, fs, until=stop))["phase"]
        prefix_cache[key] = int(past[-1]) if len(past) == j else None
    past = prefix_cache[key]
    if past is None:
        seen["short_prefix"] += 1
        continue
    old, new = labels.PHASE[int(whole[j - 1])], labels.PHASE[past]
    position = positions.get((tag, stop - 1), "unknown")
    rows.append((line, date, tag, old, new, position))
    seen["eligible"] += 1


def summarise(label, records):
    trans, dates, shifted = Counter(), Counter(), Counter()
    strata = defaultdict(Counter)
    fingerprint = hashlib.sha256()
    for line, date, tag, old, new, position in records:
        trans[old, new] += 1
        dates[date] += 1
        shifted[date] += old != new
        strata[position][old != new] += 1
        fingerprint.update(f"{line}|{date}|{tag}|{old}|{new}|{position}\n".encode("ascii"))
    total = sum(trans.values())
    miss = sum(v for (x, y), v in trans.items() if x != y)
    groups = []
    for date in sorted(dates):
        if not groups or (date - groups[-1][-1]).days > 3:
            groups.append([])
        groups[-1].append(date)
    event_first = mean(sum(shifted[d] for d in g) / sum(dates[d] for d in g) for g in groups)
    date_first = mean(mean(shifted[d] / dates[d] for d in g) for g in groups)
    print(label, "eligible", total, "mismatches", miss, "rate", f"{miss/total:.6f}", "dates", len(dates))
    print("transition_matrix", [(x, [trans[x, y] for y in labels.PHASE]) for x in labels.PHASE])
    print("equal_date_rate", f"{mean(shifted[d]/dates[d] for d in dates):.6f}")
    print("encounter_weights", "groups", len(groups), "pool_events_then_equal_encounters", f"{event_first:.6f}",
          "mean_date_rates_within_encounter_then_equal_encounters", f"{date_first:.6f}")
    print("position_mismatches", "; ".join(f"{k}:{v[True]}/{v.total()}" for k, v in sorted(strata.items())))
    print("ordered_row_sha256", fingerprint.hexdigest())


restored_tags = ("sw15_091a", "sw15_091b", "sw15_100a", "sw16_133a")
summarise("original_17_files", [row for row in rows if row[2] not in restored_tags])
summarise("restored_four_files", [row for row in rows if row[2] in restored_tags])
summarise("corrected_21_files", rows)
print("counts", sorted(seen.items()))
# Confirm whether the prior review's noted pressure windows contain source locators.
faults = {"sw15_078b": (3524.0, 3527.6), "sw14_114b": (0.0, 1.2),
          "sw16_103a": (0.0, 1.2), "sw16_134a": (0.0, 1.2)}
print("noted_fault_interval_events",
      sum(tag in faults and faults[tag][0] <= t <= faults[tag][1] for _, _, tag, t in locators))
