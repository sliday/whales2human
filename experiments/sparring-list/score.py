"""Repeat the two T-678 forecasts using list times. Read one verified input folder."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ending import diagnostic
from forecast import NAMES, long_gap, next_track
from limits import ceilings, opportunities, phase_report
from reading import PANELS, compare_clocks, listed, plots, times, verify

# Graph centres. Published before any comparison to the validated lists.
PLOT = {3: (189, 49, 22, 15, 0, 112, 12, 6, 0, 12),
        8: (129, 81, 7, 4, 0, 28, 25, 2, 0, 82)}


def emit(name, value):
    print(name, json.dumps(value, sort_keys=True, default=str), flush=True)


def replay(tracks, clock):
    ca, _, a = next_track(tracks, clock)
    cb, _, cases, b = long_gap(tracks, clock)
    return dict(cuts_A=ca, A=a, cuts_B=cb, B=b, cases=cases)


def intake(root):
    verify(root)
    data, counts = listed(root)
    emit("intake", counts)
    panels = plots(root)
    for scene, p in PANELS.items():
        xs, timing = compare_clocks(p, data[scene], panels[scene])
        emit(f"clock{scene}", timing)
        tracks, clock = times(xs, p.ticks, p.w)
        m = replay(tracks, clock)
        m["restricted"] = long_gap(tracks, clock, originally_scored=True)[3]["beat"]
        emit(f"plot{scene}", m)
        a, b = m["A"], m["B"]
        assert (sum(map(len, tracks)), m["cuts_A"]["grid"], a["n"], a["base"], a["changed"],
                b["near"], b["far"], b["near_long"], b["far_long"], b["beat"]) == PLOT[scene]
    return data


def coverage(marks, a, b):
    def count(sets):
        linked = strict = n = 0
        for keys in sets:
            n += 1
            linked += all(marks[r][i].loc is not None for r, i in keys)
            strict += all(marks[r][i].agrees for r, i in keys)
        return dict(n=n, linked=linked, horizontal=strict)

    close = [[(tr.role, i) for i in range(tr.j-4, tr.j+2)] + [(1-tr.role, j)]
             for tr, g, j in b if g == "near"]
    return dict(A=count([r.ranks for r in a if r.base != r.cue]), B=count(close))


def direction(rows):
    out = {}
    for role, name in enumerate(NAMES):
        own = [(tr, g) for tr, g, _ in rows if tr.role == role]
        if own:
            base = sum((tr.p-tr.y)**2 for tr, _ in own)
            saved = sum(tr.saving() for tr, g in own if g == "near")
            out[name] = dict(n=len(own), base=base/len(own), cue=(base-saved)/len(own))
    return out


def primary(p, pair, marks):
    tracks, c = times(pair, p.ticks)
    ca, ra, a = next_track(tracks, c)
    cb, rb, cases, b = long_gap(tracks, c)
    changes = [dict(grid=z.grid, base=NAMES[z.base], cue=NAMES[z.cue], winner=NAMES[z.truth])
               for z in ra if z.base != z.cue]
    shared = sum(bool(set(x.ranks[:-1]) & set(y.ranks[:-1])) for x, y in zip(ra, ra[1:]))
    inside = tuple(tuple(z for z in row if p.ticks[0] <= z.t <= p.ticks[1]) for row in marks)
    return dict(size=list(map(len, tracks)), cuts_A=ca, A=a, changed=changes, shared=shared,
                cuts_B=cb, B=b, cases=cases, direction=direction(rb), identified=coverage(inside, ra, rb),
                higher=ceilings(rb, tracks, c), active=long_gap(tracks, c, active=True)[3]["beat"],
                full_step=long_gap(tracks, c, active=True, full_step=True)[3]["beat"],
                alternate=long_gap(tracks, c, originally_scored=True)[3]["beat"],
                one_column=next_track(*times(pair, p.ticks, p.w))[2])


def deletions(tracks, c):
    tally = []
    for i, xs in enumerate(tracks):
        for j in range(len(xs)):
            reduced = list(tracks)
            reduced[i] = xs[:j] + xs[j+1:]
            score = replay(reduced, c)
            a, b = score["A"], score["B"]
            tally.append(dict(choices=a["n"], changes=a["changed"], gain_A=a["gain"], near=b["near"],
                              far=b["far"], gain_B=b["gain"], beat=b["beat"], A=a["support"],
                              B=b["support"], A_pass=a["meets"], B_pass=b["meets"]))

    def extent(k):
        valid = [r[k] for r in tally if r[k] is not None]
        return (min(valid), max(valid)) if valid else None

    return dict(tested=len(tally), **{k: extent(k) for k in tally[0]})


def use_optics(p, pair, marks):
    altered = tuple(tuple(z.t if z.loc is None else z.loc for z in row) for row in marks)
    left, right = p.ticks
    for old, new in zip(pair, altered):
        if any(b <= a for a, b in zip(new, new[1:])):
            return dict(stop="order")
        if any((left <= a <= right) != (left <= b <= right) for a, b in zip(old, new)):
            return dict(stop="membership")
        if right in new:
            return dict(stop="right edge")
    return replay(*times(altered, p.ticks))


def run(root):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    data = intake(root)
    pairs = {s: tuple(tuple(z.t for z in row) for row in x) for s, x in data.items()}
    for scene, p in PANELS.items():
        emit(f"listed{scene}", primary(p, pairs[scene], data[scene]))
    for scene, p in PANELS.items():
        emit(f"end{scene}", diagnostic(pairs[scene], p, direction))
    for variant in ("ticks", "scene"):
        tests, refs = [], []
        for scene, p in PANELS.items():
            tracks, c = times(pairs[scene], getattr(p, variant))
            ref = replay(tracks, c)
            if variant == "scene":
                emit(f"scene{scene}", dict(ref, size=list(map(len, tracks))))
            cells, info = opportunities(tracks, c)
            if variant == "ticks":
                info["right_switches"] = sum(cell.change == 1 for cell in cells)
                info["wrong_switches"] = sum(cell.change == -1 for cell in cells)
                assert info["right_switches"] + info["wrong_switches"] == info["switch_targets"]
            emit(f"support_{variant}{scene}", info)
            tests.append((cells, c.unit))
            refs.append(ref["A"])
        emit("phases_" + variant, phase_report(tests, refs, targets=variant == "ticks"))
    for scene, p in PANELS.items():
        emit(f"optics{scene}", use_optics(p, pairs[scene], data[scene]))
        emit(f"deletions{scene}", deletions(*times(pairs[scene], p.ticks)))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
