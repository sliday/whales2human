"""Set every published target beside the number that the reader of the plan alone got. Usage: grade.py
Standard library. Reads targets.csv and readers/NN/result.json, writes grades.csv."""
import csv, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = {p.parent.name: json.loads(p.read_text()) for p in sorted(HERE.glob("readers/*/result.json"))}


def at(plan, path):
    x = R[plan]
    for k in path.split("|"):
        x = x[int(k)] if isinstance(x, list) else x[k]
    return x


def points(plan, *paths):
    return [100 * at(plan, p) for p in paths]


def some(plan, *paths):
    return [at(plan, p) for p in paths]


c01 = lambda d: at("01", f"counts|per_date|{d}|slow") + at("01", f"counts|per_date|{d}|regular")
D1 = ("2015-03-19", "2015-03-31", "2015-04-01")
S01 = "scores|S01|primary_pairs|"
near07 = R["07"]["counts"]["accounting_cross_tag_pairs"]
p05 = lambda t, what: some("05", *(f"{'counts' if what == 'calls' else 'scores'}|{t}_{w}_{what}" for w in ("W_0_5", "W_5_15", "step_imm")))
above = lambda name: at("20", f"scores|{name}score_m") - at("20", f"scores|{name}chance_mean_m")
e11 = lambda p: some("11", *(f"scores|{p}|mse_{k}" for k in ("pace", "marginal", "full")))
ext = "counts|forward|external|"
# The same order as the targets of each plan. None: the reader did not write that number down.
# Plan 15: the reader's 551 near pairs count all nine days (published there: 532) and not the six that decide.
# 6, 72 and 45 linked calls of plan 1 are printed by readers/01/calc.py and stand in result.json only as their sum, 123.
GOT = {
    "1": [[6, 72, 45], [c01(d) for d in D1], some("01", *(f"counts|per_date|{d}|slow" for d in D1)),
          some("01", "scores|error_baseline"), some("01", "scores|error_cue"), some("01", "scores|error_pure_b")],
    "2": [[at("02", "scores|side_runs|alt: no 40 rule|windows"), at("02", "scores|side_runs|alt: no 40 rule|tags"), at("02", "scores|side_runs|alt: no 40 rule|dates")], some("02", "scores|speed_slope")],
    "3": [some("03", "counts|S01|pairs_complete", "counts|S01|groups_represented"), some("03", S01 + "entry_mae_H_ms", S01 + "entry_mae_half_ms"),
          some("03", S01 + "comparison_mae_H_ms", S01 + "comparison_mae_half_ms"), some("03", S01 + "primary_ms")],
    "4": [some("04", *("counts|" + k for k in ("eligible_rows", "units", "dates", "mixable_dates", "rows_on_mixable_dates"))), some("04", "scores|rho")],
    "5": [some("05", "counts|S01_kept", "counts|S19A_kept"), p05("S01", "calls"), p05("S19A", "calls"), p05("S01", "step"), p05("S19A", "step")],
    "6": [[at("06", "counts|singletons_right") + at("06", "counts|singletons_wrong"), at("06", "counts|singletons_right")],
          [at("06", "counts|pairs_right") + at("06", "counts|pairs_wrong"), at("06", "counts|pairs_right")], some("06", "counts|masked_issues"),
          some("06", "counts|outsider_issues_5130", "counts|later_issues_channel_1"), points("06", "scores|two_partner_control_rate")],
    "7": [[at("07", "counts|candidate_targets_chosen_tags"), sum(at("07", "counts|fates|" + k) for k in ("scored", "4a outcome missing", "4b outcome outside range")), at("07", "counts|fates|scored")],
          some("07", *("scores|error_" + k for k in ("own_history_P", "older", "midpoint", "fresh"))), some("07", "scores|primary_gain_midpoint_minus_fresh"),
          [sum(v for k, v in near07.items() if not k.endswith("S-D"))], some("07", "scores|parent_contrast_within_rec", "scores|parent_contrast_cross_tag"),
          some("07", "scores|contributions_cross_tag|all:S-D")],
    "8": [some("08", *("counts|scored_" + k for k in ("openings", "tags", "dates", "groups"))), some("08", "counts|double_fits_L15", "counts|double_fits_L5"),
          some("08", "counts|first_gap_fits_L15", "counts|first_gap_fits_L5"), points("08", "scores|double_fit_L15_gain", "scores|double_fit_L5_gain")],
    "9": [some("09", "counts|stretches", "counts|dates"), [sum(v["both_silent_seen"] for v in at("09", "counts|per_date").values())], [None], some("09", "scores|ratio")],
    "10": [some("10", "counts|parent_intervals", "counts|parent_events"), some("10", "counts|primary_events", "counts|primary_member_rows"), some("10", "scores|G_H"), some("10", "scores|G_HOM"),
           [at("10", "counts|disagreements"), at("10", "counts|disagreements") - at("10", "counts|disagreements_state_right")]],
    "11": [some("11", "counts|development|scored", "counts|later|scored"), e11("development"), e11("later")],
    "14": [some("14", "counts|p1_scored", "counts|p1_dates"), some("14", *("scores|p1_error|" + k for k in ("p", "m", "hard", "smooth"))), some("14", "counts|p2_scored", "counts|p2_dates"),
           some("14", *(f"scores|p2_error|k{k}" for k in range(1, 6))), some("14", "counts|p3_scored", "counts|p3_jumps"), some("14", *("scores|p3_brier|" + k for k in ("constant", "baseline", "full")))],
    "15": [some("15", "counts|kept_rows"), *(some("15", f"counts|{a}_scored_codas", f"counts|{a}_near_pairs_all_days") for a in ("ALL", "OVERLAP")),
           [at("15", "counts|SIZE_scored_codas"), None],
           some("15", *(f"scores|primary_15s|{a}|step" for a in ("ALL", "OVERLAP", "SIZE")))],
    "16": [some("16", "counts|voices", "counts|steps", "counts|pairs"), some("16", "scores|correlation"), [at("16", "counts|both_change"), 100 * at("16", "scores|same_new_kind_share")]],
    "17": [[at("17", "counts|forward|flow|external: 0 complete 5-40 clicks"), at("17", ext + "queries")], [at("17", ext + "any"), None, at("17", ext + "hit")],
           [at("17", "scores|extras_forward|any_start|pair_outcomes|quiet 1 moving 1"), at("17", "counts|primary|contributing_total"), None], points("17", "scores|primary_mean")],
    "20": [[at("20", "counts|cases_all")], [above("")], [above("before_")], [above(d + "_") for d in ("2003-09-10 Mediterranean", "2018-05-20 Dominica", "2019-08-29 Norway", "2021-08-03 Azores")]],
}
OTHER_VERDICT = {"5"}  # compared by hand: BROAD_15S_LOCAL against INCONCLUSIVE; the other 15 readers wrote the published verdict in their own words

rows, plans = list(csv.DictReader(open(HERE / "targets.csv"))), {}
for t in rows:
    plans.setdefault(t["rank"], []).append(t)
out, tally = [], {}
for rank, targets in plans.items():
    numbers = [t for t in targets if t["kind"] != "verdict"]
    assert len(numbers) == len(GOT[rank]), rank
    equal = total = 0
    for t, got in zip(numbers, GOT[rank]):
        want, step = [float(x) for x in t["value"].split("/")], [float(x) for x in t["step"].split("/")]
        assert len(want) == len(got), (rank, t["name"])
        for i, (w, g) in enumerate(zip(want, got)):
            ok = g is not None and abs(g - w) <= step[min(i, len(step) - 1)] + 1e-9
            equal += ok; total += 1
            if not ok:
                print(f"   plan {rank:>2s}  {t['name']}: published {w:g}, reader {'not given' if g is None else format(g, '.6g')}")
        out.append([rank, t["name"], t["value"], " / ".join("not given" if g is None else format(g, ".6g") for g in got)])
    grade = "C" if rank in OTHER_VERDICT else "A" if equal == total else "B"
    tally[grade] = tally.get(grade, 0) + 1
    out.append([rank, "grade", "", grade])
    print(f"plan {rank:>2s}  {grade}  {equal} of {total} numbers equal")
with open(HERE / "grades.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows([["rank", "name", "published", "reader"], *out])


def wilson(k, n, z=1.959964):
    m, h = (k / n + z * z / 2 / n) / (1 + z * z / n), z * ((k / n * (1 - k / n) + z * z / 4 / n) / n) ** .5 / (1 + z * z / n)
    return f"{k} of {n}, {100 * k / n:.0f}% ({100 * (m - h):.0f} to {100 * (m + h):.0f}%)"


C = list(csv.DictReader(open(HERE / "causes.csv")))
open_ = [c for c in C if c["kind"] in ("missing", "two readings")]
print("grades", dict(sorted(tally.items())))
print("P1 the text sufficed:", wilson(tally["A"], len(plans)))
print("P2 the verdict agreed:", wilson(len(plans) - len(OTHER_VERDICT), len(plans)))
print("P3 causes named before the count:", wilson(sum(c["named"] != "no" for c in open_), len(open_)),
      "| plans with every cause named:", sum(all(c["named"] != "no" for c in open_ if c["rank"] == r) for r in {c["rank"] for c in open_}), "of", len({c["rank"] for c in open_}))
print("   of these marked as moving a number:", sum("marked" in c["named"] for c in open_), "| closed by the plan's owner since:", sum(c["closed by its owner"] != "" for c in C), "of all", len(C))
print("causes by kind:", {k: sum(c["kind"] == k for c in C) for k in dict.fromkeys(c["kind"] for c in C)})
