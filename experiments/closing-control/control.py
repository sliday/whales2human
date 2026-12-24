"""Would the closing-word test (T-1661) notice people? The test itself is imported unchanged from ../closing-word.
Rules and constants: plan.md. Inputs: AMI manual annotations 1.6.2 (unpacked), S19A table.

control.py AMI retag.csv counts    build groups: decisions and silences, heard kinds never set against silences
control.py AMI retag.csv gate      planted answers among strangers, false alarms of the shuffle
control.py AMI retag.csv truth     is there a link in people at all? all scoring groups, no forecast model
control.py AMI retag.csv score     100 samples of the shape of the whale table: people and strangers
control.py AMI retag.csv more      planned variants
control.py AMI retag.csv need      how much data the test needs
"""
import collections
import os
import re
import sys
import xml.etree.ElementTree as ET
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")            # one thread a process, several times faster
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "closing-word"))
import closing_word as cw  # noqa: E402

BUILD = "ES2002", "IS1000", "TS3003"
YES = {"yeah", "yep", "yes", "mm-hmm", "mm-hm", "mm", "uh-huh", "hmm", "right"}
MARK = {"okay", "'kay", "alright", "so", "well", "and", "but"}
ACT = {1: 0, 2: 1, 3: 1, 4: 1, 6: 3, 7: 3, 5: 3, 8: 3, 11: 3, 13: 3, 9: 2, 12: 2, 14: 2, 15: 2, 16: 2}
NAMES = {"F": ("yes-word first", "linking word first", "other, up to 5 words", "other, 6 words or more"),
         "S": ("1 or 2 words", "3 to 5", "6 to 13", "14 or more"),
         "A": ("backchannel", "informs, stalls, breaks off", "assesses, comments", "suggests, offers, asks")}
GAP, PAUSE = 1000.0, .5
CODES = "FSA"
NID = "{http://nite.sourceforge.net/}id"


def code(run, how):
    n, first, act = run[2:5]
    if how == "F":
        return 0 if first in YES else 1 if first in MARK else 2 if n <= 5 else 3
    if how == "S":
        return 0 if n <= 2 else 1 if n <= 5 else 2 if n <= 13 else 3
    if how == "K":                                      # F, with the two word kinds kept to short runs
        return 3 if n > 5 else 0 if first in YES else 1 if first in MARK else 2
    return ACT.get(act, 1)


def runs(ami, name, pause):
    """runs of words of one person in one meeting: start, end, words, first word, act of the last word"""
    acts, f = {}, ami / "dialogueActs" / f"{name}.dialog-act.xml"
    if f.exists():
        for d in ET.parse(f).getroot():
            kind, span = None, None
            for x in d:
                if x.get("role") == "da-aspect":
                    kind = int(re.search(r"ami_da_(\d+)\)", x.get("href"))[1]) if "ami_da_" in x.get("href") else None
                elif x.tag.endswith("child"):
                    q = [int(i) for i in re.findall(r"words(\d+)\)", x.get("href"))]
                    span = q[0], q[-1]
            if span:
                acts.update({i: kind for i in range(span[0], span[1] + 1)})
    words = []
    for w in ET.parse(ami / "words" / f"{name}.words.xml").getroot():
        if not w.tag.endswith("w") or w.get("punc") == "true" or w.get("starttime") is None or w.get("endtime") is None:
            continue
        a, b = float(w.get("starttime")), float(w.get("endtime"))
        if b >= a and re.search(r"\w", w.text or ""):
            words.append((a, b, w.text.lower(), acts.get(int(re.search(r"words(\d+)$", w.get(NID))[1]))))
    out = []
    for a, b, t, k in sorted(words, key=lambda x: x[:2]):
        if out and a - out[-1][1] < pause:
            out[-1][1], out[-1][2], out[-1][4] = max(out[-1][1], b), out[-1][2] + 1, k
        else:
            out.append([a, b, 1, t, k])
    return out


def read(ami, pause=PAUSE):
    """group -> meeting letter -> person -> runs, and person -> seat, role"""
    who, talk = {}, {}
    for m in ET.parse(ami / "corpusResources" / "meetings.xml").getroot():
        for s in m:
            if s.tag.endswith("speaker"):
                who[m.get("observation"), s.get("nxt_agent")] = s.get("global_name"), s.get("role")
    for f in sorted((ami / "words").glob("*.words.xml")):
        m, seat = f.name.split(".")[:2]
        if re.match(r"(ES|IS|TS)\d{4}[a-d]$", m):
            talk.setdefault(m[:6], {}).setdefault(m[6], {})[who[m, seat][0]] = runs(ami, f"{m}.{seat}", pause), seat, who[m, seat][1]
    return talk


def tables(talk, how, others="own"):
    """tag -> rows as closing_word.load gives them. A tag is one person through the meetings of the group.
    others: own group; 'same' or 'next' meeting letter of the next group of that site"""
    names, D = sorted(talk), {}
    for gi, g in enumerate(names):
        site = [x for x in names if x[:2] == g[:2]]
        h = site[(site.index(g) + 1) % len(site)]
        for p in sorted({p for m in talk[g].values() for p in m}):
            rows, off = [], 0.0
            for letter in sorted(talk[g]):
                here = talk[g][letter]
                if p not in here:
                    continue
                own, seat = here[p][0], here[p][1]
                if others == "own":
                    rest = [v[0] for q, v in here.items() if q != p]
                    stop = np.inf
                else:
                    keys = sorted(talk[h])
                    want = letter if others == "same" else keys[(keys.index(letter) + 1) % len(keys)] if letter in keys else None
                    if want not in talk[h]:
                        continue
                    rest = [v[0] for v in talk[h][want].values() if v[1] != seat]
                    stop = min(max(r[1] for v in m for r in v) for m in ([v[0] for v in here.values()], rest))
                end = 0.0
                for mine, v in [(1, own)] + [(0, r) for r in rest]:
                    for r in v:
                        if r[1] <= stop:
                            rows.append([r[0] + off, r[1] + off, mine, code(r, how), 1, 0])
                            end = max(end, r[1])
                off += end + GAP
            if rows:
                D[f"hu{gi:03d}{p}"] = np.array(sorted(rows))
    return D


def decide(job):
    v, opt = job
    return cw.decisions(v, **opt)


def decided(D, pool, **opt):
    """tag -> decisions in order of time"""
    tags = sorted(D)
    return dict(zip(tags, pool.map(decide, [({t: D[t]}, opt) for t in tags], chunksize=4)))


def shape(path):
    """how many decisions each whale tag gives, by date"""
    n = collections.Counter(r[0] for r in cw.decisions(cw.load(path)))
    by = {}
    for t, k in sorted(n.items()):
        by.setdefault(t[2:5], []).append(k)
    return list(by.values())


def draw(rng, have, whales, groups):
    """[(tag, first, how many)]: one group a date, one person a tag, a contiguous block of decisions"""
    left, out = list(rng.permutation(groups)), []
    for need in sorted(whales, key=max, reverse=True):
        for g in left:
            tags, pick = list(rng.permutation([t for t in have if t[2:5] == g])), []
            for n in sorted(need, reverse=True):
                t = next((t for t in tags if len(have[t]) >= n), None)
                if t is None:
                    break
                tags.remove(t)
                pick.append((str(t), int(rng.integers(0, len(have[t]) - n + 1)), n))
            if len(pick) == len(need):
                out += pick
                left.remove(g)
                break
        else:
            raise SystemExit("no group fits")
    return out


def rows_of(have, pick):
    return [r for t, i, n in pick for r in have[t][i:i + n]]


def back_of(back, have, pick):
    """decisions of the mirrored tag inside the same stretch of time"""
    out = []
    for t, i, n in pick:
        a, b = have[t][i][1], have[t][i + n - 1][6]
        out += [r for r in back[t] if a <= -r[1] <= b]
    return out


def verdict(job):
    """p, kind on top, points, gain, points of the mirror"""
    rows, mirrored, seed, n = job
    S = cw.Score(rows)
    z, p, r = S.test(np.random.default_rng(seed), n=n)
    pts, top = S.points(r), int(np.abs(z).argmax())
    out = dict(p=p, top=top, up=z[top] > 0, pts=pts, gain=S.gain()[1], y=int(S.y.sum()), n=len(S.y), back=np.full(4, np.nan))
    if mirrored:
        B = cw.Score(mirrored)
        out["back"] = B.points(B.center(B.y - B.held(B.H, B.y)))
    b = out["back"][top] * np.sign(pts[top])
    out["lead"] = bool(p <= .05 and out["gain"] > 0 and np.sign(pts[top]) == (1 if out["up"] else -1) and not b >= abs(pts[top]) / 2)
    return out


def planted(job):
    """as closing_word.power, on one sample of strangers: kinds turned round, then silences added after kind c"""
    rows, c, add, half, seed = job
    rng, S = np.random.default_rng(seed), cw.Score(rows)
    T = cw.Score(rows)
    T.k = S.turned(rng, 1)[0]
    tags = np.unique(S.tag)
    on = np.isin(S.tag, rng.permutation(tags)[:len(tags) // 2]) if half else np.ones(len(S.y), bool)
    y = np.where((T.k == c) & (S.y == 0) & on & (rng.random(len(S.y)) < add), 1.0, S.y)
    z, p, _ = T.test(rng, y, 999)
    return p <= .05, p <= .05 and int(np.abs(z).argmax()) == c


def contrasts(have):
    """group -> kind -> (sum of weights x difference, sum of weights), inside person x own kind (yes-word or not)"""
    out = {}
    for t, rows in have.items():
        k, own, y = (np.array([r[i] for r in rows]) for i in (2, 3, 4))
        for o in (True, False):
            s = (own == 0) == o
            for c in range(4):
                x = k[s] == c
                if 0 < x.sum() < s.sum():
                    w = x.sum() * (~x).sum() / s.sum()
                    out.setdefault(t[2:5], np.zeros((4, 2)))[c] += w * (y[s][x].mean() - y[s][~x].mean()), w
    return out


def spread(C, groups, rng):
    M = np.stack([C[g] for g in groups if g in C])
    d = M.sum(0)
    boot = M[rng.integers(0, len(M), (4000, len(M)))].sum(1)
    return d[:, 0] / d[:, 1], np.percentile(boot[..., 0] / boot[..., 1], [2.5, 97.5], axis=0)


def world(talk, pool, how, others="own", back=True, **opt):
    D = tables(talk, how, others)
    return decided(D, pool, **opt), decided({t: cw.mirror({t: v})[t] for t, v in D.items()}, pool, **opt) if back else None


def batch(pool, have, back, whales, groups, seed, draws=100, n=cw.DRAWS):
    rng, jobs = np.random.default_rng(seed), []
    for i in range(draws):
        pick = draw(rng, have, whales, groups)
        jobs.append((rows_of(have, pick), back_of(back, have, pick) if back else None, [seed, i], n))
    return pool.map(verdict, jobs, chunksize=1)


def notice(R, good):
    """the first step of T-1661 is met, by a kind that people do follow, in the direction in which they do"""
    return sum(r["p"] <= .05 and good.get(r["top"]) == (1 if r["up"] else -1) for r in R)


def tell(name, R, good):
    med = np.median([r["pts"] for r in R], 0) * 100
    top = np.bincount([r["top"] for r in R if r["p"] <= .05], minlength=4)
    print(f"{name:34s} p <= .05 in {sum(r['p'] <= .05 for r in R):3d}/{len(R)}, notices {notice(R, good):3d}, full rule {sum(r['lead'] for r in R):3d}; "
          f"on top {top}; median points {med.round(1)}; median silences {np.median([r['y'] for r in R]):.0f} of {np.median([r['n'] for r in R]):.0f}; median gain {np.median([r['gain'] for r in R]):+.4f}", flush=True)


def truth(talk, pool, rng, groups, how, say=True):
    """kinds that pass the gate: kind -> direction"""
    good, H = {}, {}
    for name, o, b in (("people", "own", True), ("strangers, same meeting letter", "same", False)):
        have, back = world(talk, pool, how, o, b)
        H[name[0]] = contrasts({t: v for t, v in have.items() if t[2:5] in groups})
        if b:
            H["b"] = contrasts({t: v for t, v in back.items() if t[2:5] in groups})
            rows = [r for t, v in have.items() if t[2:5] in groups for r in v]
    full, halves = {q: spread(H[q], groups, rng) for q in "psb"}, [spread(H["p"], groups[i::2], rng)[0] for i in (0, 1)]
    if say:
        y, k = np.array([r[4] for r in rows]), np.array([r[2] for r in rows])
        print(f"\n{how}: {len(rows)} decisions, {y.sum()} silences, {len(groups)} groups. Points: silences after this kind minus after the others, same person and own kind")
    for c in range(4):
        (d, ci), (s, si), (b, bi) = [(100 * full[q][0][c], 100 * full[q][1][:, c]) for q in "psb"]
        h = [100 * x[c] for x in halves]
        ok = abs(d) >= 2 and ci[0] * ci[1] > 0 and h[0] * h[1] > 0 and h[0] * d > 0 and abs(s) <= 1 and si[0] <= 0 <= si[1]
        if ok:
            good[c] = int(np.sign(d))
        if say:
            print(f"   {NAMES.get(how, NAMES['F'])[c]:28s} silent {y[k == c].sum():4d}/{(k == c).sum():5d} ({y[k == c].mean():5.1%})  people {d:+5.1f} ({ci[0]:+.1f} to {ci[1]:+.1f}), halves {h[0]:+.1f} {h[1]:+.1f}, "
                  f"backward {b:+.1f} ({bi[0]:+.1f} to {bi[1]:+.1f}), strangers {s:+.1f} ({si[0]:+.1f} to {si[1]:+.1f})  {'PASSES' if ok else '-'}", flush=True)
    return good


def main():
    ami, whale, what = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    talk = read(ami)
    names = sorted(talk)
    groups = [f"{i:03d}" for i, g in enumerate(names) if g not in BUILD]
    whales = shape(whale)
    rng = np.random.default_rng(20261224)
    with Pool(os.cpu_count()) as pool:
        if what == "counts":
            print(len(names), "groups,", sum(map(len, talk.values())), "meetings; whale shape", whales)
            for how in CODES:
                for o in ("own", "same", "next"):
                    have, back = world(talk, pool, how, o)
                    R, B = ([r for t, v in h.items() if t[2:5] not in groups for r in v] for h in (have, back))
                    print(how, o, len(R), "decisions", sum(r[4] for r in R), "silences; backward", len(B), sum(r[4] for r in B),
                          "; heard", np.bincount([r[2] for r in R], minlength=4), "own", np.bincount([r[3] for r in R], minlength=4))
        if what == "gate":
            for how in "FS":
                have, _ = world(talk, pool, how, "same", False)
                for half in (False, True):
                    for c in range(4):
                        jobs = [(rows_of(have, draw(rng, have, whales, groups)), c, .4 if half else .2, half, [7, half, c, i]) for i in range(40)]
                        R = pool.map(planted, jobs)
                        print(f"{how}: {'+40% in half of the tags' if half else '+20% in every tag       '} after {NAMES[how][c]:28s} found {sum(b for a, b in R)}/40", flush=True)
                jobs = [(rows_of(have, draw(rng, have, whales, groups)), 0, 0, False, [8, i]) for i in range(40)]
                print(f"{how}: nothing planted, p <= .05 in {sum(a for a, b in pool.map(planted, jobs))}/40", flush=True)
        if what == "truth":
            for how in CODES:
                print("   ->", truth(talk, pool, rng, groups, how) or "VOID")
        if what == "score":
            for how in CODES:
                good = truth(talk, pool, rng, groups, how, False)
                print(f"\n{how}, kinds people follow: {({NAMES[how][c]: s for c, s in good.items()}) or 'none, VOID'}")
                for name, o in (("people", "own"), ("strangers, same meeting", "same"), ("strangers, another meeting", "next")):
                    have, back = world(talk, pool, how, o)
                    tell(name, batch(pool, have, back, whales, groups, 1), good)
        if what == "more":
            good = {how: truth(talk, pool, rng, groups, how, False) for how in "FS"}
            for how in "FS":
                print()
                for name, opt in (("silence of 30 s", dict(quiet=30.0)), ("silence of 50 s", dict(quiet=50.0)), ("silence of 120 s", dict(quiet=120.0)), ("wait of 10 s", dict(wait=10.0))):
                    for o in ("own", "same"):
                        have, back = world(talk, pool, how, o, **opt)
                        tell(f"{how} {name}, {'people' if o == 'own' else 'strangers'}", batch(pool, have, back, whales, groups, 2), good[how])
                slow = read(ami, 1.0)
                lead = {f"{gi:03d}{p}" for gi, g in enumerate(names) for m in talk[g].values() for p, v in m.items() if v[2] == "PM"}
                for o in ("own", "same"):
                    n = "people" if o == "own" else "strangers"
                    have, back = world(slow, pool, how, o)
                    tell(f"{how} pause of 1.0 s, {n}", batch(pool, have, back, whales, groups, 2), good[how])
                    have, back = world(talk, pool, how, o)
                    tell(f"{how} no project managers, {n}", batch(pool, {t: v for t, v in have.items() if t[2:] not in lead}, back, whales, groups, 2), good[how])
                    R = [r for r in batch(pool, have, back, whales, groups, 3, 400, 999) if 24 <= r["y"] <= 32]
                    tell(f"{how} 24 to 32 silences, {n}", R, good[how])
            g = truth(talk, pool, rng, groups, "K")
            for o in ("own", "same"):
                have, back = world(talk, pool, "K", o)
                tell(f"word kinds only up to 5 words, {'people' if o == 'own' else 'strangers'}", batch(pool, have, back, whales, groups, 2), g)
        if what == "need":
            for how in "FS":
                good = truth(talk, pool, rng, groups, how, False)
                print(f"\n{how}")
                for o in ("own", "same"):
                    have, back = world(talk, pool, how, o)
                    n = "people" if o == "own" else "strangers"
                    tell(f"{n}, 28 dates", batch(pool, have, back, whales * 2, groups, 4, 40, 999), good)
                    use = {t: v for t, v in have.items() if t[2:5] in groups}
                    whole = sum(map(len, use.values()))
                    for size in (2000, 4000, 8000, 16000, whole):
                        jobs = []
                        for i in range(40 if size < whole else 1):
                            pick = []
                            for t, v in use.items():
                                m = max(1, round(len(v) * size / whole))
                                pick.append((t, int(rng.integers(0, len(v) - m + 1)), m))
                            jobs.append((rows_of(have, pick), back_of(back, have, pick), [5, size, i], 999))
                        tell(f"{n}, {size} decisions", pool.map(verdict, jobs, chunksize=1), good)


if __name__ == "__main__":
    main()
