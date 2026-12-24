"""Post hoc sensor-to-sensor search. The matched object is an entire mark train."""

import argparse
import json
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter1d
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import sheets, checked, manifest
from dense import ranks
from acoustics import decode
from clock import predict

MOVES = np.r_[0, np.arange(50, 5001), -np.arange(50, 5001)]
OFFSETS = np.array(sorted(range(-10, 11), key=lambda x: (abs(x), x)))


def score(pattern, ref, q, annotation_mask=None):
    # Capture local timing imprecision without fitting a separate clock per pulse.
    y = q if annotation_mask is None else np.where(annotation_mask, 1, q)
    energy = -np.log(minimum_filter1d(y, 3))
    frames = np.rint((pattern + ref) * 1000).astype(int)
    choices = MOVES[:, None] + OFFSETS
    total = np.zeros(choices.shape)
    top = total.copy()
    for k in frames:
        a = energy[k + choices]
        total += a
        top = np.maximum(a, top)
    trim = total - top
    sel = np.argmax(trim >= trim.max(axis=1)[:, None] - 1e-12, axis=1)
    final = trim[np.arange(len(sel)), sel]
    offset = OFFSETS[sel] + MOVES
    val = energy[frames + offset[0]]
    leave = np.zeros(len(MOVES), int)
    loo = []
    for held, k in enumerate(frames):
        # Skip the held value completely, including during floating summation.
        keep = sum(energy[v + choices] for j, v in enumerate(frames) if j != held)
        chosen = np.argmax(keep >= keep.max(axis=1)[:, None] - 1e-12, axis=1)
        pos = MOVES + OFFSETS[chosen]
        rank = np.exp(-energy[k + pos])
        leave += rank <= 0.1 + 1e-12
        loo.append([int(pos[0]), float(rank[0])])
    admit = (leave >= 4) & (3 * leave >= 2 * len(frames))
    allshift = np.sort(final[1:])
    tails = len(allshift) - np.searchsorted(allshift, final - 1e-12)
    ok = admit & (tails <= 0.01 * len(allshift))
    detail = dict(
        n=len(frames),
        offset_ms=int(offset[0]),
        score=final[0],
        hits=int((np.exp(-val) <= 0.1 + 1.0e-12).sum()),
        loo_hits=int(leave[0]),
        misses=[k + 1 for k, v in enumerate(loo) if v[1] > 0.1 + 1e-12],
        at_least_as_good=int(tails[0]),
        fraction=tails[0] / len(allshift),
        pass_signal=bool(ok[0]),
    )
    return detail, final, ok


def view(root, left, right, ref, clock):
    data = left[1]
    test = right[1]
    name = "S04/" + right[0] + ".flac"
    pins = manifest("may-audio.sha256")
    pins.update(manifest("third-pulse-views.sha256"))
    fs, x = decode(checked(root / name, pins[name]))
    assert fs == 60000
    q = np.maximum(ranks(x, fs, (2000, 20000)), ranks(x, fs, (4000, 18000)))
    start = np.array([y[0] for y in test.values()])
    mask = np.zeros(len(q), bool)
    for z in np.concatenate(list(test.values())):
        mask[int(np.ceil(z * 1000 - 10)) : int(np.floor(z * 1000 + 10)) + 1] = True
    records = []
    candidates = []
    ctrl = ctrlwins = 0
    for i, pattern in sorted(data.items()):
        prior = i in ref
        missing = min(abs(start - pattern[0] - clock)) > 0.05
        row = dict(line=i, marks=len(pattern), linked=prior, missing=bool(missing))
        records.append(row)
        if (
            len(pattern) < 5
            or pattern[0] + clock < 5.12
            or pattern[-1] + clock > len(q) / 1000 - 5.12
        ):
            row["omit"] = "short_or_edge"
            continue
        if not (prior or missing):
            row["omit"] = "listed_nearby"
            continue
        details, values, ok = score(pattern, clock, q, mask if missing else None)
        row.update(details)
        if prior:
            ctrl += 1
            ctrlwins += int(ok[0])
        elif missing:
            candidates.append((row, values, ok))
            if left[0] == "sw140a_Coda_15" and i in [9, 16]:
                row["unmasked"] = score(pattern, clock, q, None)[0]
    goodcontrols = ctrl >= 3 and ctrlwins * 2 >= ctrl
    if candidates:
        maxima = np.max([v for _, v, _ in candidates], axis=0)
        count = np.sum([ok for _, _, ok in candidates], axis=0)
        for row, values, ok in candidates:
            row["queue"] = bool(goodcontrols and ok[0])
            row["family_no_worse"] = int((maxima[1:] >= values[0] - 1.0e-12).sum())
    else:
        count = np.zeros(len(MOVES), int)
    return dict(
        lag_s=clock,
        anchors=len(ref),
        controls=ctrl,
        controls_passed=ctrlwins,
        search_count=len(candidates),
        diagnostic_pass=int(count[0]),
        controls_ok=goodcontrols,
        queue=sum(int(row.get("queue", False)) for row in records),
        moved_any=int(sum(count[1:] > 0)),
        moved_mean=float(count[1:].mean()),
        records=records,
    ), count


def crossview(root):
    allbook = {
        s["stem"]: {
            r["line"]: np.array(sorted(map(float, r["times"]))) for r in s["rows"]
        }
        for s in sheets(root, True)
    }
    result = {}
    for a, b, gap in [(15, 19, 1.19), (16, 21, 18.28)]:
        names = ["sw140a_Coda_" + str(a), "sw140b_Coda_" + str(b)]
        per = []
        for left, right in (names, names[::-1]):
            src, dst = allbook[left], allbook[right]
            anchors = {}
            for i, p in src.items():
                hit = [
                    np.median(y - p)
                    for y in dst.values()
                    if len(y) == len(p) >= 3
                    and np.max(abs(np.diff(y) - np.diff(p))) <= 0.002
                    and abs(abs(y[0] - p[0]) - gap) <= 0.1
                ]
                if len(hit) == 1:
                    (partner,) = [
                        y
                        for y in dst.values()
                        if len(y) == len(p) >= 3
                        and np.max(abs(np.diff(y) - np.diff(p))) <= 0.002
                        and abs(abs(y[0] - p[0]) - gap) <= 0.1
                    ]
                    anchors[i] = partner[0] - p[0]
            assert len(anchors) >= 3
            v, count = view(
                root,
                (left, src),
                (right, dst),
                anchors,
                float(np.median(list(anchors.values()))),
            )
            result[left] = v
            per.append(count)
        total = per[0] + per[1]
        result["overlap" + str(a)] = dict(
            total=int(total[0]),
            moved_at_least=int(sum(total[1:] >= total[0])),
            maximum=int(max(total[1:])),
            average=float(np.mean(total[1:])),
        )
    return result


def calibration(out):
    d = np.load(out / "clock-private.npz")
    x, y, folds = (d[k] for k in ["train", "y", "folds"])
    p = expit(predict(x[:, :-1], y, folds))
    q = expit(predict(x, y, folds))

    def best(y, p, q):
        den = (q - p) @ (q - p)
        return np.clip((q - p) @ (y - p) / den, 0, 1) if den > 0 else 0.0

    w = best(y, p, q)

    def info(y, p, q, ex):
        diff = (y - p) ** 2 - (y - q) ** 2
        h = best(y, p, q)
        return dict(
            n=len(y),
            events=int(y.sum()),
            exposed=int(ex.sum()),
            gain=diff.mean(),
            gain_exposed_only=diff[ex].sum() / len(y),
            gain_from_refit=diff[~ex].sum() / len(y),
            oracle_weight=h,
            oracle_gain=np.mean((y - p) ** 2 - (y - p - h * (q - p)) ** 2),
            frozen_weight=w,
            frozen_gain=np.mean((y - p) ** 2 - (y - p - w * (q - p)) ** 2),
        )

    result = {"S19A": info(y, p, q, x[:, -1] > 0)}
    for name in ["S04", *sorted(set(d["dates"]))]:
        choose = np.ones(len(d["ym"]), bool) if name == "S04" else d["dates"] == name
        result[name] = info(
            d["ym"][choose],
            expit(d["may_before"][choose]),
            expit(d["may_after"][choose]),
            d["test"][choose, -1] > 0,
        )
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    r = dict(views=crossview(args.root), timing=calibration(args.out))
    for k, v in r["views"].items():
        print(k, {a: b for a, b in v.items() if a != "records"})
        for row in v.get("records", []):
            if row["missing"]:
                print(row)
    print(r["timing"])
    (args.out / "trains.json").write_text(
        json.dumps(
            r, sort_keys=True, indent=2, default=lambda v: v.item(), allow_nan=False
        )
        + "\n"
    )
