"""Post hoc checks after the independent review of w01_previous_template.py.

Run after the frozen verdict; not part of it. The frozen plan and scorer are
unchanged. Four checks:

1. Which codas carry the average gain. Each coda's date-weighted share of
   R2 - P, the five largest, and the gain left when the largest are set to
   zero or dropped.
2. Whether the S01 previous coda is complete at the forecast click, and
   split A again when it must have ended before the current coda starts.
3. A recount of the pre-plan S02 file-order probe, including how click
   counts follow each other in file order (outcome structure).
4. How many Pacific dates have one or two eligible codas.

python3 -I experiments/w01_previous_template_review.py --dominica S01/sperm-whale-dialogues.csv --pacific S02/pacific_coda_data.csv
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
T = run_path(str(HERE / "w01_previous_template.py"))
H = T["H"]


def weights(pac):
    per_date = Counter(c["day"] for c in pac)
    return np.array([1.0 / per_date[c["day"]] / len(per_date) for c in pac]), per_date


def never_matched(c):
    return all(T["template"](c["prev"], c["gaps"], j)[1] == 0.0
               for j, _, _ in H["opportunities"](c))


def check_codas(dom, pac):
    print("== 1. Which codas carry the average (post hoc)")
    w, per_date = weights(pac)
    for split in ("A", "B"):
        L = T["split_losses"](split, dom, pac, ("R2", "P"))
        d = L["R2"] - L["P"]
        share = d * w
        order = np.argsort(-share)
        print(f"  Split {split}: gain {share.sum():+.5f} (sum of date-weighted coda shares)")
        for k in order[:5]:
            c = pac[k]
            pn = c["prev"][0] if c["prev"] else None
            tag = "template features all zero" if never_matched(c) else "rhythm-matched at some click"
            print(f"    {c['day']} S02 line {c['row']}: {len(c['gaps']) + 1} clicks, previous {pn} clicks, "
                  f"{per_date[c['day']]} codas on date, {tag}; coda gain {d[k]:+.2f} bits, share {share[k]:+.4f}")
        for n_top in (1, 2, 3, 4, 5):
            zero = share[order[n_top:]].sum()
            keep = np.ones(len(pac), bool)
            keep[order[:n_top]] = False
            kept = [c for c, k in zip(pac, keep) if k]
            dm = T["date_means"](kept, d[keep])
            print(f"    largest {n_top} set to zero: {zero:+.5f}; dropped (date means re-taken, {len(dm)} dates): "
                  f"{np.mean(list(dm.values())):+.5f}")
        pos = np.sort(share[share > 0])[::-1]
        need = int(np.searchsorted(np.cumsum(pos), share.sum()) + 1)
        print(f"    codas with a positive share: {len(pos)} of {len(pac)}; the largest {need} already sum past the total")


def dominica_times(path):
    """S01 rows (frozen scorer's reader) with end time = TsTo + sum of gaps, and the
    same row numbering as closing.py (development tags, >= 9 clicks, from 2)."""
    raw = T["raw_dominica"](path)
    for r in raw:
        r["end"] = r["t"] + sum(r["gaps"])
    num, k = {}, 2
    for i, r in enumerate(raw):
        if r["tag"] in H["W01"]["DATES"] and r["n"] >= 9:
            num[k] = i
            k += 1
    byrec = defaultdict(list)
    for i, r in enumerate(raw):
        byrec[r["rec"]].append(i)
    return raw, num, byrec


def check_availability(dom, pac, path):
    print("\n== 2. Is the S01 previous coda complete at the forecast click? (post hoc)")
    raw, num, byrec = dominica_times(path)
    n_prev = late_start = opps = late_opps = matched = late_matched = 0
    starts = []
    for c in dom:
        me = raw[num[c["row"]]]
        earlier = sorted((j for j in byrec[me["rec"]] if raw[j]["t"] < me["t"] - 1e-9), key=lambda j: raw[j]["t"])
        ended = [j for j in earlier if raw[j]["end"] <= me["t"] + 1e-9]
        c["prev_ended"] = (raw[ended[-1]]["n"], raw[ended[-1]]["gaps"]) if ended else None
        c["prev_or_none"] = c["prev"] if earlier and raw[earlier[-1]]["end"] <= me["t"] + 1e-9 else None
        if not earlier:
            continue
        p = raw[earlier[-1]]
        assert (p["n"], p["gaps"]) == c["prev"], "linkage differs from the frozen scorer"
        n_prev += 1
        late_start += p["end"] > me["t"] + 1e-9
        starts.append(me["t"] - p["end"])
        for j, _, _ in H["opportunities"](c):
            t_j = me["t"] + sum(c["gaps"][:j - 1])
            m = T["template"](c["prev"], c["gaps"], j)[1] == 1.0
            late = p["end"] > t_j + 1e-9
            opps += 1; late_opps += late; matched += m; late_matched += late and m
    print(f"  Dominica codas with a previous coda: {n_prev}; previous ends after the current one starts: {late_start}")
    print(f"  current start minus previous end, s: median {np.median(starts):.3f}, min {min(starts):.3f}")
    print(f"  forecast clicks with a previous coda: {opps}; previous still running at click j: {late_opps}; "
          f"of the {matched} rhythm-matched clicks: {late_matched}")
    for c in pac:  # test codas keep the frozen linkage
        c["prev_ended"] = c["prev_or_none"] = c["prev"]
    base = T["coda_loss"](dom, pac, "R2")
    for key, label in (("prev_ended", "latest earlier coda that ended before the current one started"),
                       ("prev_or_none", "no previous coda when the latest one had not ended")):
        alt = T["coda_loss"](dom, pac, "P", key)
        s = T["gain_stats"](pac, base, alt)
        print(f"  Split A, {label}: gain {s['gain']:+.5f}, year 95% {s['lo']:+.5f} to {s['hi']:+.5f}, "
              f"omit one year {s['omit'][0]:+.5f} to {s['omit'][1]:+.5f}, dates won/lost {s['won']}/{s['lost']}")
    print("  (S02 has no times, so the same check cannot be made in the test data or in split B.)")


def digits(s):
    return int("".join(ch for ch in s if ch.isdigit()) or 0)


def check_probe(path):
    print("\n== 3. Recount of the pre-plan S02 file-order probe (post hoc)")
    with path.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    byd = defaultdict(list)
    for i, r in enumerate(rows):
        byd[r["date"]].append((i, r))
    steps = plus1 = runs = same = 0
    pairs = set()
    not_inc = not_contig = either = 0
    exp_same = 0.0
    up = eq = 0
    exp_up = exp_eq = 0.0
    for d, v in byd.items():
        nums = [digits(r["coda_number"]) for _, r in v]
        typ = [r["coda_type"] for _, r in v]
        nc = np.array([int(r["nclicks"]) for _, r in v])
        inc = all(b > a for a, b in zip(nums, nums[1:]))
        contig = v[-1][0] - v[0][0] + 1 == len(v)
        not_inc += not inc; not_contig += not contig; either += not (inc and contig)
        steps += len(v) - 1
        plus1 += sum(b - a == 1 for a, b in zip(nums, nums[1:]))
        runs += 1 + sum(a != b for a, b in zip(typ, typ[1:]))
        pairs |= {(d, t) for t in typ}
        same += sum(a == b for a, b in zip(typ, typ[1:]))
        up += int(np.sum(nc[1:] >= nc[:-1])); eq += int(np.sum(nc[1:] == nc[:-1]))
        n = len(v)
        if n > 1:
            # exact expectations under a random order within the date
            exp_same += sum(m * (m - 1) for m in Counter(typ).values()) / n
            exp_eq += sum(m * (m - 1) for m in Counter(nc.tolist()).values()) / n
            exp_up += (np.sum(nc[None, :] >= nc[:, None]) - n) / n
    counts_of_type = defaultdict(set)
    for r in rows:
        counts_of_type[r["coda_type"]].add(r["nclicks"])
    types = len(counts_of_type)
    single = sum(len(s) == 1 for s in counts_of_type.values())
    print(f"  {len(rows)} rows on {len(byd)} date strings; within-date steps {steps}, coda_number +1 at {plus1}")
    print(f"  coda_type runs within dates {runs} for {len(pairs)} date-type pairs; same type next {same}, "
          f"random order within date {exp_same:.0f}")
    print(f"  dates not increasing in coda_number {not_inc}, not one contiguous block {not_contig}, "
          f"failing at least one {either}")
    print(f"  {single} of {types} coda_type values have a single nclicks value")
    print(f"  next coda in file order has at least as many clicks: {up}, random order within date {exp_up:.0f}; "
          f"the same number of clicks: {eq}, random order {exp_eq:.0f}")


def check_dates(pac):
    print("\n== 4. Eligible Pacific codas per date (post hoc)")
    per_date = Counter(c["day"] for c in pac)
    hist = Counter(per_date.values())
    print(f"  {len(per_date)} dates; codas per date min {min(per_date.values())}, max {max(per_date.values())}; "
          f"1 coda: {hist[1]}, 2 codas: {hist[2]}, 1-2 codas: {hist[1] + hist[2]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    a = ap.parse_args()
    dom = H["load"]("dominica", a.dominica)
    pac = H["load"]("pacific", a.pacific)
    T["link_dominica"](dom, a.dominica)
    T["link_pacific"](pac, a.pacific)
    check_codas(dom, pac)
    check_availability(dom, pac, a.dominica)
    check_probe(a.pacific)
    check_dates(pac)


if __name__ == "__main__":
    main()
