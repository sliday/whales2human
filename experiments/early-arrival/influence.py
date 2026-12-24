"""Post hoc whole-recording deletions using the full replay's existing fits."""

import csv
import itertools
import json

import numpy as np
from scipy.special import expit
from check_summary import bootstrap_panel, clip_bootstrap


def report_day(records, ref, day, combine):
    # Each record is (name, ticks, events, Brier improvement SUM, interval information).
    whole = combine([r[4] for r in records])
    for key in (
        "min_n",
        "max_n",
        "continuous_lower",
        "continuous_upper",
        "discrete_min",
        "discrete_max",
    ):
        assert abs(whole[key] - ref[day][key]) < 1e-10
    ticks = sum(r[1] for r in records)
    gain = sum(r[3] for r in records)
    direction = 1 if gain > 0 else -1
    assert all(r[1] > 0 for r in records)
    # Omit a whole recording from the count recursion and sum of outer bounds.
    drops = []
    for f, r in enumerate(records):
        name, n, k, v, profile = r
        limits, _, checked = profile
        other = records[:f] + records[f + 1 :]
        rest = combine([q[4] for q in other])
        removal_gain = sum(q[3] for q in other) / sum(q[1] for q in other)
        assert abs(removal_gain - (gain - v) / (ticks - n)) < 1e-12
        assert rest["continuous_lower"] <= rest["discrete_min"] + 1e-9
        assert rest["continuous_upper"] >= rest["discrete_max"] - 1e-9
        assert (
            rest["discrete_min"] - 1e-9 <= removal_gain <= rest["discrete_max"] + 1e-9
        )
        drops.append(
            dict(
                date=day,
                record=name,
                n=int(n),
                starts=int(k),
                gain=v / n,
                sum_gain=v,
                signed_share=v / gain,
                min_n=int(limits[0]),
                max_n=int(limits[1]),
                lower_sum=limits[2],
                upper_sum=limits[3],
                max_exposed_error=limits[4],
                local_checks=checked,
                without=removal_gain,
                discrete_min=rest["discrete_min"],
                discrete_max=rest["discrete_max"],
                continuous_lower=rest["continuous_lower"],
                continuous_upper=rest["continuous_upper"],
            )
        )
    best = None
    inspected = 0
    for size in range(1, len(records)):
        worst = 1e9
        reversing = []
        for ix in itertools.combinations(range(len(records)), size):
            value = (gain - sum(records[q][3] for q in ix)) / (
                ticks - sum(records[q][1] for q in ix)
            )
            inspected += 1
            if value * direction <= 0:
                reversing.append([records[q][0] for q in ix])
                if value * direction < worst:
                    worst = value * direction
                    witness = [records[q][0] for q in ix]
        if reversing and best is None:
            best = dict(
                min_dropped=size,
                at_minimum=len(reversing),
                all_minimal=reversing,
                example=witness,
                remaining_gain=worst * direction,
            )
    order = sorted(records, key=lambda q: -q[3] * direction)

    def can_change(a, b):
        return a <= 1e-10 if direction > 0 else b >= -1e-10

    result = dict(
        files=len(records),
        n=ticks,
        day_score=gain / ticks,
        equal_files=sum(r[3] / r[1] for r in records) / len(records),
        positive=sum(r[3] > 0 for r in records),
        negative=sum(r[3] < 0 for r in records),
        largest=order[0][0],
        signed_share=order[0][3] / gain,
        after_dropping_two=sum(r[3] for r in order[2:]) / sum(r[1] for r in order[2:]),
        nontrivial_subsets=inspected,
        witness=best,
        gross_positive=sum(max(r[3], 0) for r in records),
        gross_negative=sum(min(r[3], 0) for r in records),
        min_without_one=min(r["without"] for r in drops),
        max_without_one=max(r["without"] for r in drops),
        discrete_changes=[
            r["record"]
            for r in drops
            if can_change(r["discrete_min"], r["discrete_max"])
        ],
        continuous_unprotected=[
            r["record"]
            for r in drops
            if can_change(r["continuous_lower"], r["continuous_upper"])
        ],
    )
    return result, drops


def earlier(panel, group):
    rows = panel["by_date"]
    data = {}
    for k, r in rows.items():
        label = str(group(np.array([k]))[0])
        a, n = data.get(label, (0, 0))
        data[label] = a + r["n"] * r["brier"], n + r["n"]
    n = sum(b for _, b in data.values())
    total = sum(a for a, _ in data.values())
    assert n == panel["n"] and abs(total / n - panel["brier"]) < 1e-12
    values = {k: (total - a) / (n - b) for k, (a, b) in data.items()}
    signs = list(itertools.product((1, -1), repeat=len(data)))
    tail = sum(
        sum(s * v[0] for s, v in zip(seq, data.values())) >= total - 1e-10
        for seq in signs
    )
    return dict(
        groups=len(data),
        positive=sum(a > 0 for a, b in data.values()),
        min_omit=min(values.values()),
        max_omit=max(values.values()),
        by_group=values,
        diagnostic_tail=tail / len(signs),
        signs=len(signs),
    )


def deletions(dest, per_clip, ref, combine):
    from clock import groups

    raw = np.load(dest / "clock-private.npz", allow_pickle=False)
    grid = json.loads((dest / "clock.json").read_text())["20"]
    assert raw["ym"].size == 4756
    y = raw["ym"]
    gain = (expit(raw["may_before"]) - y) ** 2 - (expit(raw["may_after"]) - y) ** 2
    base, full = raw["may_before"], raw["may_after"]
    log_gain = np.logaddexp(0, base) - np.logaddexp(0, full) - y * (base - full)
    records = {}
    for name, scored in per_clip.items():
        ix = raw["record"] == name
        assert int(ix.sum()) > 0
        (day,) = np.unique(raw["dates"][ix])
        records.setdefault(str(day), []).append(
            (name, int(sum(ix)), int(y[ix].sum()), float(gain[ix].sum()), scored)
        )
    assert sum(len(v) for v in records.values()) == 17
    reports = {}
    table = []
    for day, recs in sorted(records.items()):
        r, clip = report_day(sorted(recs), ref, day, combine)
        assert abs(grid["may"]["by_date"][day]["brier"] - r["day_score"]) < 1e-11
        for row in clip:
            row["sum_log_gain"] = float(log_gain[raw["record"] == row["record"]].sum())
        assert (
            abs(
                sum(s["sum_log_gain"] for s in clip) / r["n"]
                - grid["may"]["by_date"][day]["nats"]
            )
            < 1e-11
        )
        r["bootstrap"] = bootstrap_panel(clip)
        if len({s["record"].split("_")[0] for s in clip}) > 1:
            r["tag_stratified"] = {
                k: clip_bootstrap(clip, field, True)
                for k, field in (("brier", "sum_gain"), ("nats", "sum_log_gain"))
            }
        print(day, r, flush=True)
        reports[day] = r
        table.extend(clip)
    for k in ("common", "motion", "drop"):
        reports[k] = earlier(grid[k], groups)
    with (dest / "influence.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, list(table[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    with (dest / "influence.json").open("x") as f:
        f.write(json.dumps(reports, indent=2, sort_keys=True, allow_nan=False) + "\n")


def interaction(dest, profiles):
    """Independently rescore the seven files left after removing clip 7."""
    rec = profiles.copy()
    key = "sw143a_Coda_7"
    data = np.load(dest / "clock-private.npz", allow_pickle=False)
    may = data["dates"] == "2018-05-23"
    clip = data["record"] == key
    e = data["test"][:, -1] == 1
    p, q = expit(data["may_before"]), expit(data["may_after"])
    y = data["ym"]
    gains = (p - y) ** 2 - (q - y) ** 2

    def describe(mask):
        a = mask & e
        return dict(
            ticks=int(mask.sum()),
            exposed=int(a.sum()),
            starts=int(y[mask].sum()),
            E_starts=int(y[a].sum()),
            expected_before=float(p[a].mean()),
            expected_after=float(q[a].mean()),
            avg_observed=float(y[a].mean()),
            gain=float(gains[mask].mean()),
            sum_exposed=float(gains[a].sum()),
            sum_rest=float(gains[mask & ~e].sum()),
        )

    info = {"clip7": describe(clip), "others": describe(may & ~clip)}
    assert len(rec) == 8 and len(rec[key]) == 1
    point = rec.pop(key)[0]
    amount = point["slope"] - point["square"]
    assert point["n"] == clip.sum() and abs(amount - gains[clip].sum()) < 1e-7
    tested = []
    for combo in itertools.product(*rec.values()):
        total = sum(x["slope"] - x["square"] for x in combo)
        count = sum(x["n"] for x in combo)
        r = {
            k: all(x[k] for x in combo)
            for k in ("accepted", "complete", "fixed", "clean", "loud")
        }
        r["code"] = "".join(x["code"] for x in combo)
        r["additions"] = sum(x["A"] + x["B"] for x in combo)
        r["gain"] = total / count
        r["with_clip"] = (total + amount) / (count + point["n"])
        r["count"] = count
        tested.append(r)
    assert all(x["with_clip"] < 0 for x in tested) and len(tested) == 2401
    original = next(x for x in tested if not x["additions"])
    assert abs(original["gain"] - info["others"]["gain"]) < 1e-8
    info["original"] = original

    def details(s):
        pos = [r for r in s if r["gain"] > 0]
        return dict(
            total=len(s),
            changes=len(pos),
            min_added=min([r["additions"] for r in pos], default=None),
            lo=min(r["gain"] for r in s),
            hi=max(r["gain"] for r in s),
        )

    for nm, choose in [("fixed", [x for x in tested if x["fixed"]]), ("three", tested)]:
        accepted = [x for x in choose if x["accepted"]]
        info[nm] = dict(
            all=details(choose),
            accepted=details(accepted),
            all_required=details([r for r in accepted if r["complete"]]),
            filtered=details([r for r in accepted if r["clean"] and r["loud"]]),
        )
    (witness,) = [x for x in tested if x["fixed"] and x["accepted"] and x["gain"] > 0]
    assert witness["code"] == "AB-" and witness["additions"] == 2
    assert witness["clean"] and witness["loud"] and witness["with_clip"] < 0
    info["witness"] = witness
    with (dest / "interaction.json").open("x") as f:
        json.dump(info, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")
    return info
