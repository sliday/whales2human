#!/usr/bin/env python3
"""W03 part 4 (development-row exploration, S01 public table): the bout-density control shape.

FROZEN PLAN (fixed before any number here was computed; the corrected part-1 funnel rules are reused unchanged).

The W03 correction left two readings of the public F2 split-five close excess:
  (A) "shared bout transition where calls are also denser" (named rival in paired-starts.md) -- a population-density effect that should raise close-window co-occurrence of ANY locally-dense coda shape common in the same exchanges, not only split-five;
  (B) a split-five-specific rhythm signal (a dialogue cue), where the close>far excess should NOT appear for a disjoint control shape.
Regular-opening is the control: 4.8% of the table (185/3840), disjoint from split-five on this table (a split-five coda never opens regular-five), and equally a "both voices opened the same way" shape. The funnel's prev-call regular gate is irrelevant here: this scores the NEW calls' shapes only, over the loosened F2 population (the 907 cross-voice close/far opportunities the corrected funnel F2 admits).

Over F2 opportunities (consecutive combined-timeline starts in one REC from different Whale labels, no start between, <=1.5 s apart, each new call >=2 clicks, each label's previous call finished before both starts and began within 16 s -- the F2 gates, nothing more):
  split5-joint outcome = both new calls split-five;
  regular-joint outcome = both new calls regular-opening (>=5 clicks, first five span 360-600 ms, longest first-four gap <=1.5x shortest).
Count each by lag bucket (<=0.250 s vs farther), the role-marginal rates, the independence expectation (n_close * rate_a * rate_b), and the one-sided Fisher close>far on the 2x2 (no multiplicity guard, exploratory).

Frozen reading:
  If regular-joint also shows close>far above the marginal product comparable to split-five, rival (A) is supported (the split-five close excess is bout density, not a cue).
  If split-five has the excess and regular-opening sits at the marginal product (close ~= far ~= independence), the excess is shape-specific (B) and the bout-density rival does not explain it.
Either is recorded. Not a held test, not a transfer; same S01 development rows W01 was chosen on; `Whale` REC-local annotator label, no IPI voice check; no threshold chosen after outcomes.
"""
import csv, math, sys

CSV = sys.argv[1] if len(sys.argv) > 1 else ""
if not CSV:
    raise SystemExit("pass the pinned public S01 dialogue CSV path as argv[1]")
SEED = 20261222

def f(row, k):
    try: return float(row.get("ICI%d" % k, "") or 0)
    except Exception: return 0.0
def ic(row, n=6): return [f(row, i) for i in range(1, n + 1)]
def ncl(row):
    try: return int(float(row["nClicks"]))
    except Exception: return 0
def span5(row): return sum(ic(row)[:4])
def to(row): return float(row["TsTo"])
def end(row): return to(row) + float(row["Duration"])

def is_regular(r):
    if ncl(r) < 5: return False
    if not (0.360 <= span5(r) <= 0.600): return False
    g = ic(r); g4 = g[:4]
    if min(g4) <= 0: return False
    return max(g4) <= 1.5 * min(g4)

def is_split5(r):
    if ncl(r) != 5: return False
    g = ic(r)
    if len(g) < 4: return False
    if not (0.200 <= g[0] <= 0.320): return False
    if not (0.200 <= g[1] <= 0.320): return False
    if not (0.100 <= g[2] <= 0.200): return False
    if not (0.100 <= g[3] <= 0.200): return False
    return (g[0] + g[1]) >= 1.4 * (g[2] + g[3])

rows = list(csv.DictReader(open(CSV, newline="")))
recs = {}
for r in rows: recs.setdefault(r["REC"], []).append(r)
for k in recs: recs[k].sort(key=to)

def prev_of(label_list, start):
    mine = [x for x in label_list if end(x) <= start]
    return max(mine, key=to) if mine else None

def funnel_f2():
    opps = []
    for rec in recs.values():
        bylab = {}
        for r in rec: bylab.setdefault(r["Whale"], []).append(r)
        tl = sorted(rec, key=to)
        for i in range(len(tl) - 1):
            a, b = tl[i], tl[i + 1]
            if a["Whale"] == b["Whale"]: continue
            if abs(to(a) - to(b)) > 1.5 or ncl(a) < 2 or ncl(b) < 2: continue
            pa = prev_of(bylab[a["Whale"]], min(to(a), to(b)))
            pb = prev_of(bylab[b["Whale"]], min(to(a), to(b)))
            if pa is None or pb is None: continue
            if to(a) - to(pa) > 16.0 or to(b) - to(pb) > 16.0: continue
            opps.append((a, b))
    return opps

def fisher(c_j, c_nj, f_j, f_nj):
    def lc(nn, kk):
        if kk < 0 or kk > nn: return -1e300
        return math.lgamma(nn + 1) - math.lgamma(kk + 1) - math.lgamma(nn - kk + 1)
    n_c, n_f = c_j + c_nj, f_j + f_nj
    K = c_j + f_j; N = n_c + n_f
    ps = [math.exp(lc(n_c, k) + lc(n_f, K - k) - lc(N, K)) for k in range(max(0, K - n_f), min(K, n_c) + 1)]
    po = sum(ps) or 1e-300
    tail = sum(ps[k - max(0, K - n_f)] for k in range(c_j, min(K, n_c) + 1))
    return tail / po

def shape_joint(opps, pred):
    return sum(1 for a, b in opps if pred(a) and pred(b))

f2 = funnel_f2()
close = [(a, b) for a, b in f2 if abs(to(a) - to(b)) <= 0.250]
far = [(a, b) for a, b in f2 if abs(to(a) - to(b)) > 0.250]
n_c, n_f = len(close), len(far)

jc_s = shape_joint(close, is_split5); jf_s = shape_joint(far, is_split5)
jc_r = shape_joint(close, is_regular); jf_r = shape_joint(far, is_regular)
ra_s = sum(1 for a, b in f2 if is_split5(a)) / max(1, len(f2))
rb_s = sum(1 for a, b in f2 if is_split5(b)) / max(1, len(f2))
ra_r = sum(1 for a, b in f2 if is_regular(a)) / max(1, len(f2))
rb_r = sum(1 for a, b in f2 if is_regular(b)) / max(1, len(f2))
ea_s = n_c * ra_s * rb_s; ef_s = n_f * ra_s * rb_s
ea_r = n_c * ra_r * rb_r; ef_r = n_f * ra_r * rb_r

print("== W03 part-4: regular-opening control shape on the F2 population (EXPLORATORY) ==")
print("F2: n=%d close=%d far=%d" % (len(f2), n_c, n_f))
print("split5: rate_a=%.4f rate_b=%.4f | close joint %d/%d(%.4f) far joint %d/%d(%.4f) | E_close=%.2f E_far=%.2f fisher_close_gt_far=%.4f" % (
    ra_s, rb_s, jc_s, n_c, jc_s / max(1, n_c), jf_s, n_f, jf_s / max(1, n_f), ea_s, ef_s,
    fisher(jc_s, n_c - jc_s, jf_s, n_f - jf_s)))
print("regular: rate_a=%.4f rate_b=%.4f | close joint %d/%d(%.4f) far joint %d/%d(%.4f) | E_close=%.2f E_far=%.2f fisher_close_gt_far=%.4f" % (
    ra_r, rb_r, jc_r, n_c, jc_r / max(1, n_c), jf_r, n_f, jf_r / max(1, n_f), ea_r, ef_r,
    fisher(jc_r, n_c - jc_r, jf_r, n_f - jf_r)))
print("table_split5:  [%d %d | %d %d]" % (jc_s, n_c - jc_s, jf_s, n_f - jf_s))
print("table_regular: [%d %d | %d %d]" % (jc_r, n_c - jc_r, jf_r, n_f - jf_r))
print("frozen_read: if regular-joint also shows close>far above the marginal product comparable to split-five, the shared-bout-density rival (A) is supported (the split-five close excess is bout density, not a cue); if split-five has the excess and regular-opening sits at the marginal product (close ~= far ~= independence), the excess is shape-specific (B) and the rival does not explain it. Either reading recorded. Not a held test, not a transfer; same S01 development rows W01 was chosen on; `Whale` REC-local annotator label, no IPI voice check; no threshold after outcomes. Scope: 187 of the %d F2 pairs come from already-scored dates from 2015-04-01 on (not development rows); some exchanges appear on two tags and are counted once per tag -- separate and deduplicate before any held claim." % len(f2))