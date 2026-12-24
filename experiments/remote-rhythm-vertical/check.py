"""Direct source recount and augmented least-squares check for the T01 plan."""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D, InvalidOperation
import math
from pathlib import Path
import runpy

main = runpy.run_path(str(Path(__file__).with_name("score.py")))
np, loadmat = main["np"], main["loadmat"]
TAGS = main["TAGS"]


def annotations(file):
    views = defaultdict(list)
    with file.open(newline="", encoding="utf-8-sig") as stream:
        for key, raw in enumerate(csv.DictReader(stream), 2):
            if raw["Tag"] not in TAGS:
                continue
            try:
                time = D(raw["TsTo"])
            except InvalidOperation:
                continue
            if not time.is_finite():
                continue
            number = int(raw["nClicks"]) if raw["nClicks"].isdigit() else 1
            role = int(raw["Whale"]) if raw["Whale"].isdigit() else 0
            if not ((role == 1 and raw["Focal"] == "1.0") or
                    (role > 1 and raw["Focal"] == "0.0")):
                role = 0
            marks = [time]
            for field in [f"ICI{i}" for i in range(1, min(41, number))]:
                try:
                    gap = D(raw[field])
                except InvalidOperation:
                    break
                if not gap.is_finite() or gap <= 0:
                    break
                marks.append(marks[-1]+gap)
            views[raw["Tag"]].append((time, key, raw["REC"], role, marks))
    return {tag: sorted(view) for tag, view in views.items()}


def interval_slope(fs, data, first, final):
    ticks = np.arange(first, final+1)/float(fs)
    z = data[first:final+1]
    return float(np.cov(ticks, z, ddof=0)[0, 1]/np.var(ticks))


def reconstruct(tag, view, source):
    mat = loadmat(source, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs = D(str(mat["fs"]))
    pressure, pitch = mat["p"], mat["pitch"]
    release = TAGS[tag][2]
    limit = len(pressure) if release is None else min(len(pressure), math.ceil((release-30)*fs))
    deep = np.flatnonzero(np.isfinite(pressure[:limit]) & (pressure[:limit] > 5))
    if not len(deep):
        return {}, Counter()
    left, right = deep[[0, -1]]
    i = lambda t: math.floor(t*fs)

    def slope(a, b):
        return interval_slope(fs, pressure, i(a), i(b))

    mark_set = [(mark, k) for _, k, _, _, marks in view for mark in marks]
    starts = Counter(row[0] for row in view)
    prior = defaultdict(list)
    issued, complete = Counter(), {}
    last_issued = D("-Infinity")
    for t, key, rec, source_role, marks in view:
        if source_role < 2 or not rec or starts[t] > 1:
            continue
        q = t+3
        observed = [m for m in marks if m <= q]
        gaps = [b-a for a, b in zip(observed, observed[1:])]
        if len(observed) < 3 or observed[-1] > t+D("2.5") or min(gaps) < D(".015"):
            continue
        if any(k != key and mark <= q and abs(mark-c) <= D(".002")
               for c in observed for mark, k in mark_set):
            continue
        group = prior[rec, source_role, len(gaps)]
        previous = [row for row in group if row[0]+3 <= t and D(".25") <= t-row[2] <= 30]
        group.append((t, key, observed[-1], gaps))
        if not previous:
            continue
        low, high = i(t-20), i(q)
        if low < left or high > right or pressure[i(t)] < 2 or pressure[high] < 2:
            continue
        if not all(np.isfinite(v[low:high+1]).all() for v in [pressure, pitch]):
            continue
        if t-last_issued < 8:
            continue
        last_issued = t
        issued["issued"] += 1
        final = i(q+D("4.5"))
        if final > right or not np.isfinite(pressure[high:final+1]).all():
            issued["censored"] += 1
            continue
        old_t, old_key, old_end, old_gaps = previous[-1]
        span, old_span = observed[-1]-t, old_end-old_t
        x = sum(abs(a*old_span-b*span) for a, b in zip(gaps, old_gaps))/(2*span*old_span)
        aa, bb = i(t-D(".25")), i(q)
        speed = slope(t-D("4.25"), t-D(".25"))
        earlier = slope(t-D("8.25"), t-D("4.25"))
        eighth = slope(t-D("12.25"), t-D("8.25"))
        twelfth = slope(t-D("16.25"), t-D("12.25"))
        issue = slope(q-4, q)
        own2, prev2 = slope(q-2, q), slope(q-4, q-2)
        rival = [pressure[aa], pitch[aa], pressure[bb], pitch[bb],
                 pressure[bb]-pressure[aa], pitch[bb]-pitch[aa], pitch[aa]-pitch[i(t-D("4.25"))],
                 speed, earlier, eighth, twelfth, issue, own2, prev2,
                 abs(speed-earlier), abs(issue-speed), abs(own2-prev2)]
        for cls in (1, 2, 3):
            previous20 = [u for u, _, r, v, _ in view if t-20 <= u < t
                          and (v == 1 if cls == 1 else v > 1 if cls == 2 else v == source_role and r == rec)]
            rival.extend((sum(u >= t-5 for u in previous20), len(previous20),
                          float(t-max(previous20)) if previous20 else 20))
        rival.append(sum(v == 1 and t <= u <= q for u, _, _, v, _ in view))
        rival.append(sum(v > 1 and t <= u <= q and k != key for u, k, _, v, _ in view))
        earlier_rec = [u for u, _, r, _, _ in view if r == rec and u < t]
        rival.extend((math.log1p(len(earlier_rec)), math.log1p(float(t-min(earlier_rec))) if earlier_rec else 0,
                      len(observed), math.log(float(span)), math.log(float(old_span)), math.log1p(float(t-old_end))))
        outcome = slope(q+D(".5"), q+D("4.5"))-speed
        complete[key] = (old_key, float(x), speed, outcome, rival)
    issued["complete"] = len(complete)
    return complete, issued


def augment_fit(train, weights, test, increments):
    selected = np.asarray([row[4]+([row[1]] if increments else []) for row in train])
    apply = np.asarray([row[4]+([row[1]] if increments else []) for row in test])
    target = np.abs([row[3] for row in train])
    w = np.asarray(weights)
    varying = np.flatnonzero(np.max(selected, axis=0) != np.min(selected, axis=0))
    x, z = selected[:, varying], apply[:, varying]
    mean = (w @ x)/sum(w)
    std = np.sqrt((w @ ((x-mean)**2))/sum(w))
    left = np.column_stack((np.ones(len(x)), (x-mean)/std))*np.sqrt(w)[:, None]
    right = np.r_[np.abs(target)*np.sqrt(w), np.zeros(len(varying))]
    penalty = np.column_stack((np.zeros(len(varying)), np.eye(len(varying))*math.sqrt(10)))
    fitted = np.linalg.lstsq(np.vstack((left, penalty)), right, rcond=None)[0]
    return np.maximum(fitted[0]+(z-mean)/std @ fitted[1:], 0)


def direct_folds(samples):
    date_losses = []
    independent_predictions = {}
    for tag, cases in samples.items():
        wearer = TAGS[tag][1]
        donors = [s for s in samples if s != tag and (wearer is None or TAGS[s][1] != wearer)]
        if len(donors) < 3:
            return None, {}
        pooled = [row for donor in donors for row in samples[donor].values()]
        test = list(cases.values())
        weights = [len(pooled)/len(donors)/len(samples[donor]) for donor in donors for _ in samples[donor]]
        history, rhythm = [augment_fit(pooled, weights, test, flag) for flag in (False, True)]
        truth = np.abs([v[3] for v in test])
        date_losses.append([np.mean((truth-a)**2) for a in (history, rhythm)])
        independent_predictions.update({k: (a, b) for k, a, b in zip(cases, history, rhythm)})
    return np.mean(date_losses, axis=0), independent_predictions


def verify(retag, root, details):
    main["check_hash"](retag, main["RETAG"])
    files = main["sensor_paths"](root)
    independent_views = annotations(retag)
    reference_views = main["read_rows"](retag)
    samples, reference_cases = {}, []
    for tag, (_, _, release) in TAGS.items():
        by_key, counts = reconstruct(tag, independent_views[tag], files[tag])
        ref = main["Sensor"](files[tag], release, 5)
        ref_counts = Counter()
        ref_cases = main["cases_for"](tag, reference_views[tag], ref, ref_counts)
        assert counts["issued"] == ref_counts["issued"] and counts["censored"] == ref_counts["censored"], tag
        assert list(by_key) == [case.cue.row.key for case in ref_cases], tag
        for case in ref_cases:
            old, x, v0, dx, rival = by_key[case.cue.row.key]
            assert old == case.cue.previous, case.cue.row.key
            assert np.isclose(x, case.cue.x, atol=1e-12, rtol=0), case.cue.row.key
            assert np.allclose([v0, dx, *rival], [case.v0, case.dx, *case.features], atol=1e-10, rtol=0), case.cue.row.key
        high = sum(row[1] >= .03 for row in by_key.values())
        if len(by_key) >= 10 and 2 <= high <= len(by_key)-2:
            samples[tag] = by_key
            reference_cases.extend(ref_cases)
    assert set(samples) == main["eligible"](reference_cases)
    n = sum(map(len, samples.values()))
    print(f"Source recount agrees. {n} cases on {len(samples)} eligible dates.")
    if len(samples) < 6 or n < 80:
        return
    losses, independent_predictions = direct_folds(samples)
    if losses is None:
        assert main["fold_masks"](np.asarray([c.tag for c in reference_cases])) is None
        print("Training support gap agrees")
        return
    ref = main["Panel"](reference_cases)
    rival, rhythm, result = ref.summary()
    for case, a, b in zip(reference_cases, rival, rhythm):
        assert np.allclose(independent_predictions[case.cue.row.key], (a, b), atol=1e-10, rtol=0)
    assert np.allclose(losses, (result["rival"], result["rhythm"]), atol=1e-10, rtol=0)
    if details is not None:
        with details.open(encoding="utf-8", newline="") as stream:
            seen = set()
            for row in csv.DictReader(stream):
                key = int(row["current_row"])
                seen.add(key)
                assert np.allclose(independent_predictions[key], (float(row["history"]), float(row["rhythm"])),
                                   atol=1e-10, rtol=0)
            assert seen == independent_predictions.keys()
    largest = min(samples, key=lambda k: (-len(samples[k]), TAGS[k][0]))
    subset = {tag: value for tag, value in samples.items() if tag != largest}
    omission, _ = direct_folds(subset)
    omit_ref = main["Panel"]([case for case in reference_cases if case.tag != largest])
    if omission is not None:
        summary = omit_ref.summary()[2]
        assert np.allclose(omission, (summary["rival"], summary["rhythm"]), atol=1e-10, rtol=0)
        print(f"Independent gain without {largest} {omission[0]-omission[1]:.10f}")

    shifted = Counter(case.tag for case in reference_cases if case.backward is not None)
    paired = [case for case in reference_cases if case.backward is not None and shifted[case.tag] >= 5]
    timer = main["backward_control"](reference_cases)
    if timer["resolved"]:
        for side in ("forward", "backward"):
            shared = defaultdict(dict)
            for case in paired:
                row = samples[case.tag][case.cue.row.key]
                if side == "backward":
                    features, dx, v0, _, _ = case.backward
                    row = (row[0], row[1], v0, dx, list(features))
                shared[case.tag][case.cue.row.key] = row
            timed, _ = direct_folds(shared)
            change = 100*(timed[0]-timed[1])/timed[0]
            assert len(paired) == timer[side]["n"] and np.isclose(change, timer[side]["percent"], atol=1e-8, rtol=0)
            print(f"Independent {side} gain on {len(paired)} common cases {change:.5f}%")
    print(f"Independent equal-date MSE {losses[0]:.10f} -> {losses[1]:.10f}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("retag", type=Path)
    cli.add_argument("sensor_dir", type=Path)
    cli.add_argument("--details", type=Path)
    args = cli.parse_args()
    verify(args.retag, args.sensor_dir, args.details)
