"""End-aware own-clock sensitivity for T-1806's who-joined-whom cases."""
import argparse
import csv
import importlib.util
import hashlib
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("t1806_score", Path(__file__).with_name("score.py"))
score = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(score)

BIN = 0.25
NBIN = 120
HORIZON = 15.0
VIEWS = set(score.FIRST)


def deduplicate(codas):
    """Collapse only same-voice repeated marks in the same recording."""
    keep = []
    for c in sorted(codas, key=lambda x: x.line):
        dup = False
        for q in keep:
            if (q.tag, q.rec, q.voice) != (c.tag, c.rec, c.voice):
                continue
            if abs(q.t - c.t) <= score.MS2 and len(q.clicks) == len(c.clicks) and all(
                    abs((b-a) - (d-e)) <= score.MS2
                    for a, b, d, e in zip(q.clicks, q.clicks[1:], c.clicks, c.clicks[1:])):
                dup = True
                break
        if not dup:
            keep.append(c)
    return keep


def completion_intervals(codas):
    groups = defaultdict(list)
    rec_last = {}
    for c in codas:
        groups[c.date, c.tag, c.rec, c.voice].append(c)
        key = (c.date, c.tag, c.rec)
        rec_last[key] = max(rec_last.get(key, float("-inf")), float(c.t))
    info = {}
    for own in groups.values():
        own.sort(key=lambda c: (c.t, c.line))
        for i, c in enumerate(own):
            end = float(c.clicks[-1])
            prev = float(c.t-own[i-1].clicks[-1]) if i else None
            nxt = own[i+1] if i+1 < len(own) else None
            if c.clean and not c.disputed and nxt and float(nxt.t) > end:
                span, event = float(nxt.t)-end, float(nxt.t)-end < 30
            elif nxt:
                span, event = max(0.0, float(nxt.t)-end), False
            else:
                stop = rec_last[c.date, c.tag, c.rec]
                span, event = min(30.0, max(0.0, stop-end)), False
            if c.clean and not c.disputed:
                info[id(c)] = (end, prev, span, event)
    return info


class EndClock:
    def __init__(self, codas, info, cases):
        self.info = info
        self.median, self.rates = {}, {}
        for cls in (0, 1):
            mine = [c for c in codas if c.focal == 1-cls and c.clean and not c.disputed]
            prior = [info[id(c)][1] for c in mine if info[id(c)][1] is not None and info[id(c)][1] <= 15]
            self.median[cls] = statistics.median(prior) if prior else 0.0
            groups = [[], [], []]
            for c in mine:
                groups[score.pace(info[id(c)][1], self.median[cls])].append(c)
            ev, base_risk, cens = self.table(mine, info)
            # Use the same half-censor risk table and class baseline as T-1806.
            base = [e/r if r else 0.0 for e, r in zip(ev, base_risk)]
            for g, panel in enumerate(groups):
                pe, pr, _ = self.table(panel, info)
                self.rates[cls, g] = [
                    -math.log(1-min((e+10*b)/(r+10), .99))/BIN
                    for e, b, r in zip(pe, base, pr)
                ] + [0.0]
        plain = [k for k in cases if k.cue == 0]
        self.newcomer = sum(k.newcomer for k in plain)/sum(k.wait for k in plain) if plain else 0.0

    @staticmethod
    def table(panel, info):
        ev, gone, cens = [0]*NBIN, [0]*(NBIN+1), [0]*NBIN
        for c in panel:
            end, prev, span, event = info[id(c)]
            b = min(int(span/BIN), NBIN)
            gone[b] += 1
            if b < NBIN:
                (ev if event else cens)[b] += 1
        risk, left = [], len(panel)
        for b in range(NBIN):
            risk.append(left-cens[b]/2)
            left -= gone[b]
        return ev, risk, cens

    def race(self, rec, case):
        now, deadline = float(case.t+1), float(case.t+16)
        tracks = []
        for voice, own in rec.voices.items():
            past = [c for c in own if c.t <= now]
            if not past:
                continue
            c = past[-1]
            end = float(c.clicks[-1])
            if now-end > 30:
                continue
            cls = 1-c.focal
            i = own.index(c)
            prev = float(c.t-own[i-1].clicks[-1]) if i else None
            g = score.pace(prev, self.median[cls])
            tracks.append((cls, now-end, self.rates[cls, g]))
        cuts = {0.0, deadline-now}
        for _, age, _ in tracks:
            b = max(0, int(max(age, 0)/BIN)+1)
            while b <= NBIN:
                v = b*BIN-age
                if 0 < v < deadline-now: cuts.add(v)
                b += 1
        cuts = sorted(cuts)
        alive, won = 1.0, [0.0, 0.0]
        for lo, hi in zip(cuts, cuts[1:]):
            mid = (lo+hi)/2
            rates = [0.0, self.newcomer]
            for cls, age, curve in tracks:
                if age+mid >= 0:
                    rates[cls] += curve[min(int((age+mid)/BIN), NBIN)]
            total = sum(rates)
            if total:
                lost = alive * -math.expm1(-total*(hi-lo))
                won[0] += lost*rates[0]/total
                won[1] += lost*rates[1]/total
                alive -= lost
        return won[1]/sum(won) if sum(won) else .5


def main(root, case_path=None, positive_only=False):
    root = Path(root)
    raw = (root/"retag.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise SystemExit("retag.csv checksum differs")
    original_checked = score.checked
    score.checked = lambda path, name: raw if name == "retagged.csv" else original_checked(path, name)
    codas, skipped = score.read_s19a(root)
    score.mark_disputed(codas)
    codas = deduplicate([c for c in codas if c.tag in VIEWS])
    study = score.Study(codas)
    rec_by = {(r.codas[0].date, r.codas[0].tag, r.codas[0].rec): r for r in study.recs}
    pairs, rows_out = [], []
    exclusions = defaultdict(int)
    for case in study.pairs_all:
        rec = case.home
        nxt = rec.outcome(case.t+1)
        if nxt is None or nxt.t > case.t+16:
            exclusions[case.date, case.cue, "no next by deadline"] += 1
            rows_out.append((case.date, case.tag, case.rec, case.line, case.cue, "censored:no-next", "", ""))
            continue
        if nxt.focal is None:
            exclusions[case.date, case.cue, "unlabelled next"] += 1
            rows_out.append((case.date, case.tag, case.rec, case.line, case.cue, "censored:unlabelled", "", nxt.t))
            continue
        own = [c for c in rec.voices[nxt.voice] if c.t <= case.t+1]
        if own and own[-1].clicks[-1] > nxt.t:
            exclusions[case.date, case.cue, "start before own coda end"] += 1
            rows_out.append((case.date, case.tag, case.rec, case.line, case.cue, "censored:own-coda-active", "", nxt.t))
            continue
        case.y = 1-nxt.focal
        case.next, case.wait = nxt, float(nxt.t-(case.t+1))
        pairs.append(case)

    dates = sorted({k.date for k in pairs})
    counts = defaultdict(lambda: [0, 0, 0])
    for k in pairs:
        counts[k.date][0] += 1
        counts[k.date][1] += int(k.y == 1)
        counts[k.date][2] += int(k.cue == .5)
    # Count each clean interval once before the held-date splits.
    info = completion_intervals(codas)
    zero = [c for c in codas if id(c) in info and info[id(c)][2] == 0]
    rec_last = {}
    own_last = {}
    for c in codas:
        key = (c.date, c.tag, c.rec)
        rec_last[key] = max(c.t, rec_last.get(key, c.t))
        own_last[key, c.voice] = max(c.t, own_last.get((key, c.voice), c.t))
    terminal = [c for c in zero
                if own_last[(c.date, c.tag, c.rec), c.voice] == c.t
                and rec_last[c.date, c.tag, c.rec] < c.clicks[-1]]
    print(f"clean={len(info)} zero_span={len(zero)} terminal={len(terminal)} "
          f"other_zero={len(zero) - len(terminal)} positive_only={positive_only}")

    # LOO duration-clock offset, then fixed-offset logistic coefficient.
    def coefficient(rows, drop=None, details=False):
        fitrows = []
        probs = {}
        clocks = {}
        for k in rows:
            excluded = {k.date}
            if drop is not None:
                excluded.add(drop)
            key = frozenset(excluded)
            if key not in clocks:
                train = [c for c in codas if c.date not in excluded
                         and id(c) in info and (not positive_only or info[id(c)][2] > 0)]
                tcases = [q for q in study.all if q.date not in excluded]
                clocks[key] = EndClock(train, info, tcases)
            clock = clocks[key]
            p = clock.race(k.home, k)
            probs[id(k)] = p
            fitrows.append((1, k.y, k.cue, score.logit(p)))
        result = score.fit(fitrows)[1]
        return (result, probs) if details else result
    rho_start = score.fit([(1,k.y,k.cue,score.logit(k.p)) for k in pairs])[1]
    rho_end, probs = coefficient(pairs, details=True)
    delete_probs = defaultdict(dict)
    for d in dates:
        _, pp = coefficient([k for k in pairs if k.date != d], d, details=True)
        for k in pairs:
            if k.date != d:
                delete_probs[id(k)][d] = pp[id(k)]
    for k in pairs:
        rows_out.append((k.date, k.tag, k.rec, k.line, k.cue, f"scored:y{k.y}", probs[id(k)], k.next.t,
                         *(delete_probs[id(k)].get(d, "") for d in dates)))
    if case_path:
        with Path(case_path).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(("date", "tag", "REC", "source_line", "join_order", "status", "p_nonwearer", "next_start",
                        *("p_drop_"+d for d in dates)))
            w.writerows(sorted(rows_out, key=lambda r:(r[0],r[1],r[2],r[3])))
    loo = [coefficient([k for k in pairs if k.date != d], d) for d in dates]
    mean = sum(loo)/len(loo)
    se = math.sqrt((len(loo)-1)/len(loo)*sum((x-mean)**2 for x in loo))
    t = score.T975.get(len(loo)-1, 2.2)
    lo, hi = rho_end-t*se, rho_end+t*se
    bycue = {cue: (sum(k.y for k in pairs if k.cue == cue), sum(k.cue == cue for k in pairs),
                   len({k.date for k in pairs if k.cue == cue})) for cue in (.5, -.5)}
    supported = all(n >= 20 and nd >= 5 for _, n, nd in bycue.values()) and len(dates) >= 8
    print(f"valid={len(codas)} invalid={sum(skipped[t] for t in VIEWS)} pairs={len(study.pairs_all)} scored={len(pairs)} dates={len(dates)}")
    print(f"rho_start={rho_start:+.6f} rho_end={rho_end:+.6f} delta={rho_end-rho_start:+.6f} jack95=[{lo:+.6f},{hi:+.6f}]")
    print(f"support={supported} by_join_order={bycue}")
    for d in sorted(set(c.tag[2:5] for c in codas)):
        vals = counts[d]
        print(f"DATE {d} scored={vals[0]} nonwearer_next={vals[1]} companion_joined={vals[2]}")
    for d, deleted in zip(dates, loo):
        train = [c for c in codas if c.date != d and id(c) in info
                 and (not positive_only or info[id(c)][2] > 0)]
        support = [sum(c.focal == f for c in train) for f in (0, 1)]
        print(f"FOLD {d} train_other={support[0]} train_wearer={support[1]} "
              f"rho_without_date={deleted:+.6f}")
        for cue in (.5, -.5):
            arm = [k for k in pairs if k.date == d and k.cue == cue]
            censored = sum(v for (dt, cls, _), v in exclusions.items()
                           if dt == d and cls == cue)
            expected = sum(probs[id(k)] for k in arm)
            print(f"ARM {d} cue={cue:+.1f} n={len(arm)} censored={censored} "
                  f"observed={sum(k.y for k in arm)} expected={expected:.6f}")
    for key, n in sorted(exclusions.items()):
        print(f"CENSORED date={key[0]} cue={key[1]:+.1f} reason={key[2]} n={n}")
    if not supported:
        print("VERDICT abstain: sparse support")
    elif lo <= 0 <= hi and abs(rho_end) < abs(rho_start):
        print("VERDICT duration/opportunity rival supported for this endpoint")
    elif hi < 0:
        print("VERDICT duration/opportunity rival insufficient")
    else:
        print("VERDICT inconclusive")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("input_dir")
    ap.add_argument("--cases", help="write a local case ledger outside the repository")
    ap.add_argument("--positive-only", action="store_true",
                    help="omit zero-exposure training rows in the post-review sensitivity")
    args = ap.parse_args()
    main(args.input_dir, args.cases, args.positive_only)
