"""Post hoc checks of caller_dive.py, added after independent review.

Not in the plan. The verdict stays the one caller_dive.py --held prints.

    python3 -I experiments/caller_dive_review.py RETAG.csv S06_DIR experiments/w02-later.sha256

1. Clocks. For each same-date tag pair, the offset implied by codas both tags
   list (same click count, first four intervals within 3 ms, any voice) is
   compared with the S19A TagOnTime offset the plan's clarification used.
2. Double-credit rule (b) and the held-out score, once on the planned
   TagOnTime clock (reproduces caller_dive.py) and once with the shared-click
   offsets of T-1229 (experiments/companion-stop/companion_stop.py) for the
   two dates whose TagOnTime clock is about an hour off (sw078a/b/c, sw090a/b).
3. A bootstrap over whole held-out dates (2,000 draws, seed 0) beside the
   planned cluster bootstrap.
4. How far movement alone separates the held-out outcomes: vertical speed of
   away, returning and fast codas, and how many held-out codas each model put
   on the wrong side of 0.5.
"""
import importlib.util
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("caller_dive", HERE / "caller_dive.py")
cd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cd)

TAGS = cd.DEV_TAGS + cd.HELD_TAGS
# Seconds to add to the first tag's TagOnTime, from T-1229's shared clicks.
SHARED = {"sw078b": ("sw078a", 1224.22), "sw078c": ("sw078a", 2466.84),
          "sw090b": ("sw090a", 1449.72)}


def shared_offsets(rows, meta):
    print("1. Same-date clocks: offset of the second tag's clock (s)")
    for i, x in enumerate(TAGS):
        for y in TAGS[i + 1:]:
            if meta[x][0] != meta[y][0]:
                continue
            a = [c for c in rows[x] if c["n"] >= 5]
            b = [c for c in rows[y] if c["n"] >= 5]
            ia = np.array([c["ici"][:4] for c in a])
            ib = np.array([c["ici"][:4] for c in b])
            same = (np.array([c["n"] for c in a])[:, None] == np.array([c["n"] for c in b])[None, :])
            same &= np.max(np.abs(ia[:, None, :] - ib[None, :, :]), axis=2) <= 0.003
            d = np.array([a[p]["t"] - b[q]["t"] for p, q in zip(*np.nonzero(same))])
            on = (meta[y][1] - meta[x][1]) if None not in (meta[x][1], meta[y][1]) else None
            if len(d):
                k = np.array([np.sum(np.abs(d - v) <= 1.0) for v in d])
                best = d[np.abs(d - d[np.argmax(k)]) <= 1.0]
                est = f"densest {np.median(best):+.1f} (n={len(best)} of {len(d)} matches)"
            else:
                est = "no shared codas"
            print(f"  {x}/{y} {meta[x][0]}: TagOnTime {on:+.0f}; shared codas {est}" if on is not None
                  else f"  {x}/{y} {meta[x][0]}: no TagOnTime; shared codas {est}")


def corrected(meta):
    out = {t: list(v) for t, v in meta.items()}
    for tag, (ref, off) in SHARED.items():
        out[tag][1] = meta[ref][1] + off
    return out


def run(label, rows, meta, recs, conf):
    print(f"\n2. {label}")
    flagged = cd.cross_duplicates(rows, meta, TAGS)
    print("  rule (b) flags: " + ", ".join(
        f"{t[2:]} {sum(c['line'] in flagged for c in rows[t])}" for t in TAGS
        if any(c["line"] in flagged for c in rows[t])))
    log = defaultdict(int)
    ev = {}
    for tag in TAGS:
        ev[tag] = cd.events(tag, rows[tag], recs[tag], flagged | conf[tag], log)
    print("  funnel: " + "; ".join(f"{k} {v}" for k, v in log.items() if v))
    dev = [e for t in cd.DEV_TAGS for e in ev[t]]
    held = [e for t in cd.HELD_TAGS for e in ev[t]]
    rival, full = cd.fit(dev, cd.RIVAL), cd.fit(dev, cd.RIVAL + ["fast"])
    print(f"  development: {len(dev)} codas, {len({e['exc'] for e in dev})} excursions; "
          f"fitted fast weight {full['b'][-1]:+.3f}")
    gain, per, lo, nexc, ndates = cd.score(rival, full, held, meta, f"  held-out ({label})")
    c = [full["b"][-1] > 0, gain > 0, lo > 0, sum(v > 0 for v in per.values()) > len(per) / 2]
    v = ("INCONCLUSIVE (too few)" if ndates < 3 or nexc < 10 else
         "HELD" if all(c) else "FAILED" if not c[1] else "INCONCLUSIVE")
    print(f"  verdict rule would give: {v}")
    er, ef = cd.exc_mean(held, cd.loss(rival, held)), cd.exc_mean(held, cd.loss(full, held))
    bydate = defaultdict(list)
    for k in er:
        bydate[meta[k[0]][0]].append(er[k] - ef[k])
    groups = list(bydate.values())
    rng = np.random.default_rng(0)
    reps = [np.mean([x for i in rng.integers(0, len(groups), len(groups)) for x in groups[i]])
            for _ in range(2000)]
    dlo, dhi = np.percentile(reps, [2.5, 97.5])
    print(f"3. bootstrap over {len(groups)} whole dates: 95% interval {dlo:+.5f} .. {dhi:+.5f}")
    return dev, held, rival, full


def separation(held, rival, full, dev):
    print("\n4. Movement and the held-out outcomes (planned clock)")
    away = [e["vz"] for e in held if e["away"]]
    back = [e["vz"] for e in held if not e["away"]]
    fast = [e for e in held if e["fast"]]
    print(f"  away codas {len(away)}: lowest vertical speed {min(away):+.2f} m/s")
    print(f"  returning codas {len(back)}: highest vertical speed {max(back):+.2f} m/s")
    print(f"  fast codas {len(fast)}: away {sum(e['away'] for e in fast)}, "
          f"lowest vertical speed {min(e['vz'] for e in fast):+.2f} m/s")
    for name, m in (("movement", rival), ("with the opening", full)):
        for part, ev in (("held-out", held), ("development (in sample)", dev)):
            p = np.exp(-cd.loss(m, ev))  # probability given to the observed outcome
            print(f"  {name}, {part}: {int(np.sum(p < 0.5))} of {len(ev)} codas on the wrong side "
                  f"of 0.5; lowest probability of the observed outcome {p.min():.3f}")


def main():
    retag, tagdir, extra = sys.argv[1], sys.argv[2], sys.argv[3]
    known = cd.known_hashes(extra)
    rows, meta = cd.load_rows(retag)
    shared_offsets(rows, meta)
    recs = {t: cd.load_tag(tagdir, t, known) for t in TAGS}
    conf = {t: cd.conflicts(rows[t]) for t in TAGS}
    dev, held, rival, full = run("planned TagOnTime clock", rows, meta, recs, conf)
    run("shared-click clock for 078a/b/c and 090a/b", rows, corrected(meta), recs, conf)
    separation(held, rival, full, dev)


if __name__ == "__main__":
    main()
