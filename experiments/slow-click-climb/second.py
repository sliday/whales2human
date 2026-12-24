"""Second program for plan.md, written from its text and the PDF alone.
Usage: python3 -I second.py appB.pdf   (needs pymupdf and numpy)"""
import sys
import numpy as np
import pymupdf

RULE = {"16_126a": 2, "16_130a": 12, "16_131a": 22, "16_134a": 28, "16_134b": 34, "16_135a": 46,
        "16_136a": 58, "17_179a": 70, "17_180a": 80, "17_182a": 92, "17_182b": 108, "17_184a": 120,
        "17_186a": 130, "17_186b": 146, "17_188a": 158, "17_191a": 172}
TEST = {"19_241a": 182, "19_241b": 195, "19_243a": 208, "19_244a": 218, "19_245a": 230, "19_248ab": 240,
        "19_250ab": 256, "19_253ab": 268, "19_253c": 275, "19_254a": 285, "19_255ab": 298, "19_255c": 311,
        "19_259b": 331}
BLACK, MAGENTA, BLUE, GREEN = (0, 0, 0), (1, 0, 1), (0, 0, 1), (.49, 1, .631)
DARK, LIGHT = (.149, .149, .149), (.873, .873, .873)
DRAWS = 200_000


def is_colour(c, want):
    return c is not None and max(abs(a - b) for a, b in zip(c, want)) < .006


def corners(shape):
    return np.array([(q.x, q.y) for i in shape["items"] if i[0] == "l" for q in i[1:]])


def read(doc, number, by_clock=False):
    """One page as a record in whole seconds, counted from the first corner of the curve or by the clock."""
    page = doc[number - 1]
    shapes, words = page.get_drawings(), page.get_text("words")
    lines = [(s, corners(s)) for s in shapes if s["type"] == "s" and all(i[0] == "l" for i in s["items"])]

    level, right = [], 0
    for s, p in lines:
        if is_colour(s["color"], LIGHT) and np.ptp(p[:, 1]) < .01 and 380 < p[0, 1] < 556:
            level.append(p[0, 1])
            right = max(right, p[:, 0].max())
    level = sorted(set(np.round(level, 2)))
    label = sorted((w[1], int(w[4])) for w in words if w[2] < 59 and 380 < w[1] < 556 and w[4].isdigit())
    assert len(level) == len(label) and label[0][1] == 0
    to_depth = np.polyfit(level, [v for _, v in label], 1)

    low = max(p[:, 1].max() for s, p in lines if is_colour(s["color"], DARK))
    tick = sorted({round(p[0, 0], 2) for s, p in lines if is_colour(s["color"], DARK)
                   and np.ptp(p[:, 0]) < .01 and p[:, 1].max() > low - .1 and np.ptp(p[:, 1]) < 40})
    hour, days, last = [], 0, -1
    for x, text in sorted(((w[0] + w[2]) / 2, w[4]) for w in words if w[1] > 660 and ":" in w[4]):
        h = int(text[:2]) + int(text[3:]) / 60
        days += h < last
        last = h
        near = min(tick, key=lambda t: abs(t - x))
        assert abs(near - x) < 2
        hour.append((near, 3600 * (h + 24 * days)))
    to_clock = np.polyfit(*zip(*hour), 1)
    assert abs(to_clock[0] - 60) < .2

    curve, click, green, blue, session = [], [], [], [], []
    for s in shapes:
        r = s["rect"]
        x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if not (level[0] - 12 <= y <= 556 and 58 < x < right):
            continue
        bends = any(i[0] == "c" for i in s["items"])
        if s["type"] == "f" and bends:
            if is_colour(s["fill"], GREEN):
                green.append(x)
            elif is_colour(s["fill"], BLUE):
                blue.append(x)
        elif s["type"] == "s" and not bends:
            p = corners(s)
            if not len(p):
                continue
            if is_colour(s["color"], BLACK):
                curve.append(p)
            elif is_colour(s["color"], MAGENTA):
                click.append((p[:, 0].min(), p[:, 0].max()))
            elif s["width"] > 1.5 and np.ptp(p[:, 0]) < .01 and 380 <= p[:, 1].min() <= 400:
                session.append(x)

    p = np.concatenate(curve)
    p = p[np.argsort(p[:, 0], kind="stable")]
    clock = np.polyval(to_clock, p[:, 0])
    start = np.ceil(clock[0]) if by_clock else clock[0]
    second = lambda x: np.polyval(to_clock, np.asarray(x, float)) - start
    t = clock - start
    n = int(t[-1]) + 1
    clicking = np.zeros(n, bool)
    for a, b in click:
        a, b = second([a, b])
        clicking[max(0, int(np.ceil(a))):int(np.floor(b)) + 1] = True
    edge = sorted(second(session)) if session else []
    if len(edge) % 2:
        edge.append(n)
    jump = np.where(np.diff(t) > 60)[0]
    return dict(depth=np.interp(np.arange(n), t, np.polyval(to_depth, p[:, 1])), clicking=clicking,
                slow=np.sort(np.rint(second(green)).astype(int)) if green else np.zeros(0, int),
                buzz=np.sort(np.rint(second(blue)).astype(int)) if blue else np.zeros(0, int),
                sessions=list(zip(edge[::2], edge[1::2])), gaps=[(t[i], t[i + 1]) for i in jump], start=start)


def dives(rec):
    """Rule 1, as (first second deeper than 10 m, first second back at 10 m or less)."""
    deep = np.r_[False, rec["depth"] > 10, False].astype(int)
    out = []
    for a, b in zip(np.where(np.diff(deep) == 1)[0], np.where(np.diff(deep) == -1)[0]):
        if a == 0 or b >= len(rec["depth"]) or b - a <= 60 or rec["depth"][a:b].max() < 100:
            continue
        if rec["clicking"][a:b].any() and not any(g < b and h > a for g, h in rec["gaps"]):
            out.append((a, b))
    return out


def since(marks, n):
    """Seconds since the last mark at each second; very large before the first."""
    last = np.full(n, -10.0 ** 9)
    marks = marks[(marks >= 0) & (marks < n)]
    last[marks] = marks
    return np.arange(n) - np.maximum.accumulate(last)


def collect(recs, wide=True, extra=False, state=False, quiet=False, drop=None):
    """Rules 2-5. For each moment: the whale and the outcomes, its own first."""
    near, fast = (.2, .4) if wide else (.1, .2)
    out = []
    for name, rec in recs.items():
        d, on = rec["depth"], rec["clicking"]
        n = len(d)
        speed = np.full(n, np.nan)
        speed[20:] = (d[:-20] - d[20:]) / 20
        slow = rec["slow"] if drop is None else rec["slow"][~drop[name]]
        buzz = np.log1p(np.minimum(since(rec["buzz"], n) / 60, 60))
        late = since(np.where(on)[0], n) > 30
        cases = []
        for a, b in dives(rec):
            if quiet and any(s <= b and e >= a for s, e in rec["sessions"]):
                continue
            first = a + np.argmax(on[a:b])
            mine = slow[(slow >= a) & (slow < b)]
            hit = [s for s in mine if s > first and d[s] >= 100 and speed[s] >= .3]
            cases.append((a, b, first, mine[0] if len(mine) else b, hit[0] if hit else None))

        def outcome(s, b):
            rest = d[s:b]
            return ((d[s] - 10) / (b - s), rest.max() <= d[s] + 5,
                    (rest - np.minimum.accumulate(rest)).max() <= 5, not on[s + 30:b].any())

        for k, (a, b, _, _, m) in enumerate(cases):
            if m is None:
                continue
            row = [outcome(m, b)]
            for j, (a2, b2, first, stop, _) in enumerate(cases):
                s = np.arange(first + 1, stop)
                if j == k or not len(s):
                    continue
                dd, ds = abs(d[s] - d[m]), abs(speed[s] - speed[m])
                ok = (dd <= near * d[m]) & (ds <= fast)
                if state:
                    ok &= late[s] == late[m]
                if not ok.any():
                    continue
                cost = dd / (near * d[m]) + ds / fast
                if extra:
                    cost = cost + abs((s - a2) - (m - a)) / 600 + abs(buzz[s] - buzz[m])
                row.append(outcome(s[ok][np.argmin(cost[ok])], b2))
            out.append((name, np.array(row, float)))
    return out


def score(found, which=0):
    """Rules 6 and 7: whales, seen, others, difference and chance."""
    rows = [(w, r[:, which]) for w, r in found if len(r) >= 3]
    if not rows:
        return None
    seen = np.array([r[0] for _, r in rows])
    rest = np.array([r[1:].mean() for _, r in rows])
    rng = np.random.default_rng(1)
    total = np.zeros(DRAWS)
    for _, r in rows:
        total += (r - (r.sum() - r) / (len(r) - 1))[rng.integers(len(r), size=DRAWS)]
    chance = (1 + (total >= (seen - rest).sum() - 1e-9).sum()) / (1 + DRAWS)
    return np.array([w for w, _ in rows]), seen, rest, (seen - rest).mean(), chance


def two_tags(recs):
    """Slow clicks within 10 s of one on another tag, by time of day, at most two days apart."""
    drop = {}
    for name, rec in recs.items():
        drop[name] = np.zeros(len(rec["slow"]), bool)
        for other, r2 in recs.items():
            if other == name or other[:2] != name[:2] or abs(int(other[3:6]) - int(name[3:6])) > 2:
                continue
            if len(rec["slow"]) and len(r2["slow"]):
                gap = abs((rec["slow"] + rec["start"])[:, None] - (r2["slow"] + r2["start"])[None]) % 86400
                drop[name] |= (np.minimum(gap, 86400 - gap) <= 10).any(1)
    return drop


def line(title, found, which=0):
    got = score(found, which)
    if got is None:
        print(f"{title:<48} {len(found):>3}   0")
        return
    w, seen, rest, diff, p = got
    print(f"{title:<48} {len(found):>3} {len(seen):>3} {len(set(w)):>3} {seen.mean():6.2f} {rest.mean():6.2f} "
          f"{diff:+6.2f}  {p:.5f}")


def report(title, recs):
    print(f"\n{title}: {len(recs)} tags, {sum(len(dives(r)) for r in recs.values())} dives, "
          f"{sum(len(r['slow']) for r in recs.values())} slow clicks")
    print(f"{'':<48} all  sc.  wh.  seen others   diff  chance")
    main = collect(recs)
    line("The rule", main)
    line("Never more than 5 m deeper than at the moment", main, 1)
    line("Never sinks more than 5 m at any later time", main, 2)
    line("No regular clicking from 30 s on", main, 3)
    line("Also time into the dive and last buzz", collect(recs, extra=True))
    line("Also clicking or not", collect(recs, state=True))
    line("Depth within 10%, speed within 0.2 m/s", collect(recs, wide=False))
    line("Dives outside sound sessions", collect(recs, quiet=True))
    drop = two_tags(recs)
    line(f"Without {sum(d.sum() for d in drop.values())} slow clicks on two tags", collect(recs, drop=drop))
    got = score(main)
    if got is None:
        print("No decision")
        return
    w, seen, rest, diff, p = got
    whales = sorted(set(w))
    for x in whales:
        print(f"  {x:<9} {(w == x).sum():>3} moments  seen {seen[w == x].mean():.2f}  others {rest[w == x].mean():.2f}")
    if len(whales) > 1:
        without = {x: (seen - rest)[w != x].mean() for x in whales}
        x = min(without, key=without.get)
        print(f"  Smallest difference without one whale: {without[x]:+.2f} (without {x})")
    if len(seen) < 10 or len(whales) < 3:
        print("Rule 8: no decision")
    else:
        print("Rule 8:", "held" if diff > 0 and p < .05 and min(without.values()) > 0 else "not held")


if __name__ == "__main__":
    pdf = pymupdf.open(sys.argv[1])
    for title, pages in (("2016-17", RULE), ("2019", TEST)):
        if title in sys.argv[2:] or len(sys.argv) == 2:
            report(title, {name: read(pdf, n) for name, n in pages.items()})
            line("The rule on whole seconds of the clock",
                 collect({name: read(pdf, n, by_clock=True) for name, n in pages.items()}))
