"""T02 #608. Three-buoy forecasts, fourth-buoy arrival and geometry checks."""
from collections import Counter
import hashlib
from pathlib import Path
from statistics import median
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arrival_fetch import FILES
import close_lead as lead

MS, RATE = lead.MS, lead.RATE
END = 120*RATE


def locations(pos, p, fourth, speed=1450):
    """Multi-start damped Gauss-Newton in each horizontal plane."""
    receivers = pos[:, :, p.t//RATE]
    observed = np.array([p.x, p.y, fourth])/MS
    angles = np.arange(8)*np.pi/4
    ring = 1000*np.stack([np.cos(angles), np.sin(angles)], axis=1)
    xy = np.tile(np.vstack([[0, 0], ring])+receivers[:, :2].mean(axis=0), (3, 1))
    z = np.repeat([-20., -100., -250.], 9)
    best = np.full(len(z), np.inf)
    solutions = np.zeros((len(z), 3))
    residual = np.zeros((len(z), 3))
    for _ in range(25):
        points = np.column_stack([xy, z])
        delta = points[:, None, :] - receivers
        dist = np.linalg.norm(delta, axis=2)
        error = (dist[:, 1:]-dist[:, :1])/(speed/1000) - observed
        loss = (error**2).sum(axis=1)
        take = loss < best
        best[take], solutions[take], residual[take] = loss[take], points[take], error[take]
        unit = delta[:, :, :2]/dist[:, :, None]
        jac = (unit[:, 1:]-unit[:, :1])/(speed/1000)
        jt = jac.transpose(0, 2, 1)
        step = np.linalg.solve(jt @ jac + .0001*np.eye(2), jt @ error[:, :, None])
        xy = np.clip(xy - step[:, :, 0], -4000, 4000)
    return solutions[np.max(abs(residual), axis=1) <= 5], np.sqrt(best.min()/3)


def load(root, day):
    manifest = Path(__file__).with_name("arrival-rebound.sha256")
    hashes = {k: v for v, k in (s.split() for s in manifest.read_text().splitlines())}

    def read(key):
        f = root/(day+key+".npy")
        data = np.load(f, allow_pickle=False)
        if hashlib.sha256(data.tobytes()).hexdigest() != hashes[f.name]:
            raise ValueError(f.name)
        return data

    pos = read("-relative")
    channels = [lead.detect(read(k))[0] for k in "BCDA"]
    return pos, channels


def analyze(day, pos, channels):
    def limit(i, j):
        distance = np.linalg.norm(pos[i]-pos[j], axis=0).max()
        return int(np.ceil((distance+25)/1.4))*MS

    bounds = (limit(0, 1), limit(0, 2), limit(1, 2), limit(0, 3))
    table = lead.triples(channels[:3], bounds)
    ref, _, _, check = channels
    decoy = sorted((t+30*RATE) % END for t in check)
    n = Counter()
    a_paths = lead.histories(table, 3, n)
    b_paths = lead.histories(table, 4, n)
    print(day, "detections", *map(len, channels), "histories", len(a_paths), len(b_paths))
    scores = []
    used = set()
    for t, b in b_paths.items():
        if t > END-2500*MS:
            n["edge"] += 1
            continue
        recent = lead.window(list(a_paths), t-255*MS, 245*MS)
        a = next((a_paths[s] for s in reversed(recent) if lead.distinct(a_paths[s], b)), None)
        gaps = np.diff([p.t for p in b])
        base = int(median(gaps))
        if a:
            prev = b[-2].t-a[-2].t
            now = t-a[-1].t
            change = 10*MS if 10*MS <= prev <= 500*MS and prev-now >= 20*MS else 0
            own = 10*MS if gaps[-2]-gaps[-1] >= 20*MS else 0
            n["issued"] += 1
            n["adjusted"] += int(change > 0)
        # Nothing below enters the forecast.
        follow = lead.first(table, ref, b[-1], False)
        status = ("missing" if not follow else "ambiguous" if len(follow) > 1
                  else "early" if follow[0].t-t <= 300*MS else "return")
        n[status] += 1
        witness = lead.fourth(b, check, bounds[3])
        shifted = lead.fourth(b, decoy, bounds[3])
        n["fourth"] += int(witness is not None)
        n["rotated"] += int(shifted is not None)
        ok = False
        sites = []
        if witness is not None:
            sites, rms = locations(pos, b[-1], witness)
            fake, _ = locations(pos, b[-1], witness-50*MS)
            n["fit"] += int(len(sites) > 0)
            n["fake_fit"] += int(len(fake) > 0)
            if status == "return":
                center = follow[0].t+witness
                ok = len(lead.window(check, center, lead.TOL)) == 1
                early = len(lead.window(check, center-50*MS, lead.TOL)) == 1
                ids = {(j, tick) for p in b+follow for j, tick in enumerate(p.times())}
                if not ids & used:
                    used.update(ids)
                    n.update(disjoint=1, disjoint_hit=int(ok), disjoint_early=int(early))
                n.update(tested=1, hit=int(ok), early_hit=int(early))
                print("verify", day, t, witness, center, int(ok), int(early), round(rms, 3),
                      len(sites), len(fake))
        if not a:
            continue
        n["pair_"+status] += 1
        if status != "return":
            print("abstain", day, t, prev, now, change, status)
            continue
        gap = follow[0].t-t
        losses = [abs(gap-base-d)/MS for d in (0, change, own, 10*MS)]
        w = lead.fourth(a, check, bounds[3])
        strict = separated = False
        if ok and w is not None:
            leads = [u-v for u, v in zip(b[-1].times(), a[-1].times())]
            strict = min(*leads, now+witness-w) > 0
            other, _ = locations(pos, a[-1], w)
            if strict:
                print("strict paths", day, a, b, follow, w, witness)
            if len(other) and len(sites):
                separated = np.linalg.norm(other[:, None]-sites, axis=2).min() > 100
        scores.append(losses)
        n.update(changed=int(change > 0), strict=int(strict), separated=int(separated))
        print("trial", day, t, prev, now, base, gap, change, *losses, strict, separated)
    print(day, dict(n), "losses", np.mean(scores, axis=0) if scores else "none")
    return np.mean(scores, axis=0) if n["changed"] >= 5 else None


if __name__ == "__main__":
    results = []
    for file in FILES:
        day = file[:10]
        scores = analyze(day, *load(Path(sys.argv[1]), day))
        if scores is not None:
            results.append(scores)
    if len(results) >= 2:
        print("overall", np.mean(results, axis=0))
        for i in range(len(results)):
            print("omit", i, np.delete(results, i, axis=0).mean(axis=0))
    else:
        print("inconclusive", len(results), "supported dates")
