# Two kinds of pause on one Azores whale: undecided, and not explained by prey echoes

**On one whale outside `S429C`, bottom-of-dive pauses after a late click did not clearly follow longer series or show calmer movement than abrupt pauses — both planned primaries are undecided.**
Only 14 abrupt bottom pauses occurred across 27 dives (against 120 announced pauses, an 8.6:1 imbalance). Prey echoes in the 5 s before the pause did **not** distinguish abrupt from announced pauses, and zero feeding buzzes overlapped either class.

2026-12-25 · @sliday with Gemini · Follow-up to [T-1767](late-click.md) fourth plan · [Frozen plan](../../experiments/azores-two-pauses/plan.md) ([`a520e170a`](https://github.com/sliday/whales2human/commit/a520e170a730b04092cd59f080381a70ce6637b6), coding note [`71cb2cbb8`](https://github.com/sliday/whales2human/commit/71cb2cbb80c21552f8c7a368a80a943667fe99c9)) · [Replay](../../experiments/README.md#azores-two-pauses)

## Closest result and scope

[T-1767](late-click.md)'s fourth plan ([`plan-4.md`](../../experiments/late-click/plan-4.md)) tested hunting pauses at the bottom of a dive (`>= 300 m` max depth, `>= 80%` of dive max depth, vertical speed `< 0.5 m/s` over the prior 20 s) on `S429C` and `S06`. Announced pauses (last gap 5–40% longer than the prior five-gap median) followed **longer series** (`+13.1%`, 97.5% CI `+7.1%` to `+20.6%`), had **less turning** (`−11.6%`, `−16.4%` to `−5.6%`) and were **shorter pauses** (`−14.7%`, `−18.4%` to `−9.8%`) than abrupt pauses (last gap within ±2%).

Here I apply those exact click-time and bottom-of-dive rules to `sw17_196a` (Tønnesen, Oliveira, Johnson and Madsen 2020, Dryad/Zenodo `3981161`, CC0; [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c) / [S744A](../../SOURCES.md#s744a-azores-click-trains)). This is the **same single whale** scored for the late-click pause ratio in T-1767's second plan (and used in buzz/echo studies `T-1400`, `T-2279`, `T-2473`, `T-2580`), never previously scored for T-1767's fourth plan or prey-echo distinction. Because `sw17_196a_dive.mat` provides `pitch_data` (25 Hz) without `roll`, `head` or `Aw`, body movement uses absolute pitch-change rate (`|d(pitch)/dt|`) in the same `[-2, 0]` minus `[-12, -6] s` windows and `+ 1e-4` log floor as [`move.py`](../../experiments/late-click/move.py). This is a single-whale test of biosonar timing, not population transfer and not a listener claim.

## Primary comparison (announced minus abrupt)

Across 157,633 unique clicks (0 non-finite, 0 duplicates), 157,081 gaps were `< 3 s` and 525 pauses reached `>= 3 s`. Exclusions left 205 bottom pauses: 2 with `e <= 6`, 94 with `< 21` consecutive usual gaps `[0.2, 2.5] s`, 14 on dives `< 300 m`, 154 above 80% of max depth and 56 with vertical speed `>= 0.5 m/s`. Of the 205 bottom pauses, 60 fell outside the ratio bands, leaving **120 announced**, **14 abrupt** (within ±2%) and **25 wide abrupt** (5% early to 2% late) across **21 dives**. Dives 17, 21 and 23 had scalar `NaN` echogram fields and were excluded from all echo comparisons (and also contributed zero classified bottom pauses).

| Metric | Observed | 97.5% dive-cluster CI | LODO range | Equal-dive mean (11 paired dives) | T-1767 (`S429C`/`S06`) | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Series length** (primary) | −1.72% | −11.87% to +7.90% | −3.06% to +0.93% | +0.80% (7+ / 4−) | +13.1% (+7.1 to +20.6) | **undecided** |
| **Pitch-rate move** (primary proxy) | −8.49% | −27.94% to +23.22% | −14.48% to −0.96% | −5.10% (5+ / 6−) | −11.6% (−16.4 to −5.6) | **undecided** |
| Pause duration (no vote) | −7.36% | −17.75% to +4.78% | −10.64% to −4.94% | −9.31% (2+ / 9−) | −14.7% (−18.4 to −9.8) | descriptive |

With **wide abrupt** (5% early to 2% late; 120 vs 25 pauses, 13 paired dives):

- **Series length:** `+1.77%` (97.5% CI `−7.70%` to `+11.95%`, LODO `−0.51%` to `+4.55%`, eq-dive `+0.39%` [7+/6−]).
- **Pitch-rate move:** flips sign to **`+5.52%`** (97.5% CI `−13.72%` to `+35.66%`, LODO `+0.95%` to `+11.06%`, eq-dive `+12.52%` [7+/6−]).
- **Pause duration:** `−7.24%` (97.5% CI `−15.18%` to `+1.93%`, LODO `−10.03%` to `−5.54%`, eq-dive `−7.47%` [3+/10−]).

All 10,000 dive-cluster bootstrap draws were defined (`random.Random(1767)`). An independent second implementation ([`check.py`](../../experiments/azores-two-pauses/check.py)) using explicit Python loops and sorted-list medians reproduced every count, point estimate and confidence limit identically.

## Prey-echo and buzz rival checks (abrupt minus announced)

If abrupt pauses were triggered by detecting prey, they should show more prey echoes immediately before the last click (`[-5, 0] s`) than announced pauses, and more than shifted baseline windows earlier in the same train.

| Measure (`abrupt − announced`) | Observed | 97.5% dive-cluster CI | LODO range | Equal-dive mean |
| --- | ---: | ---: | ---: | ---: |
| Prey echo in `[-5, 0] s` (binary) | −0.0345 | −0.3333 to +0.2349 | −0.0870 to +0.0450 | +0.0234 (5+ / 6−) |
| Prey echo count in `[-5, 0] s` | −0.0929 | −1.0087 to +0.7924 | −0.2650 to +0.1327 | +0.1857 (4+ / 7−) |
| Shifted control `[-15, -10] s` (binary) | −0.1964 | −0.5204 to +0.1154 | −0.2619 to −0.1106 | −0.1032 (4+ / 6−) |
| Shifted control `[-65, -60] s` (binary) | −0.0012 | −0.3125 to +0.3065 | −0.0863 to +0.0450 | −0.0208 (4+ / 6−) |
| `echo_per_click[e] > 0` | −0.0083 | −0.0288 to +0.0000 | −0.0095 to +0.0000 | +0.0000 (0+ / 0−) |
| `echo_per_click[e−4..e] > 0` | +0.0560 | −0.1818 to +0.3671 | −0.0085 to +0.0996 | +0.1543 (3+ / 4−) |

Prey echoes occurred in `[-5, 0] s` before **47/120 (39.2%)** announced pauses and **5/14 (35.7%)** abrupt pauses (`echo_confounded = False`). **Zero** feeding buzzes from `sw17_196a_buzz.mat` overlapped `[-5, +5] s` or started during either pause class (0/120 announced, 0/14 abrupt), because requiring 21 consecutive usual gaps `[0.2, 2.5] s` already excludes buzz transitions.

Restricting to pauses with **no prey echo in `[-5, 0] s`** (73 announced vs 9 abrupt across 19 dives, 8 paired):

- **Series length:** `−5.73%` (97.5% CI `−17.70%` to `+8.24%`).
- **Pitch-rate move:** `−17.58%` (97.5% CI `−36.58%` to `+23.28%`).
- **Pause duration:** `−5.14%` (97.5% CI `−19.42%` to `+10.75%`).

## Dive-by-dive table and counterexamples

| Dive | Announced (`n`, mean run, gap, prey5) | Abrupt (`n`, mean run, gap, prey5) |
| ---: | --- | --- |
| 1 | 5 (99.4, 6.03 s, 3) | 0 |
| 2 | 2 (174.5, 5.20 s, 1) | 0 |
| 3 | 9 (180.7, 4.45 s, 9) | 0 |
| 4 | 7 (200.0, 5.52 s, 5) | 2 (206.5, 5.45 s, 0) |
| 5 | 6 (181.8, 5.21 s, 2) | 1 (183.0, 6.78 s, 1) |
| 6 | 7 (199.0, 4.78 s, 2) | 2 (200.0, 5.21 s, 1) |
| 7 | 4 (180.5, 5.12 s, 1) | 1 (170.0, 6.23 s, 0) |
| 8 | 6 (205.5, 5.36 s, 2) | 0 |
| 9 | 4 (206.2, 5.35 s, 1) | 1 (187.0, 5.53 s, 0) |
| 10 | 7 (167.1, 5.12 s, 1) | 1 (160.0, 5.83 s, 0) |
| 11 | 3 (198.7, 4.70 s, 1) | 2 (180.0, 5.76 s, 1) |
| 12 | 6 (199.0, 5.96 s, 3) | 0 |
| 13 | 5 (185.2, 5.53 s, 2) | 0 |
| 14 | 8 (212.2, 5.11 s, 3) | 0 |
| 15 | 5 (164.0, 5.92 s, 0) | 0 |
| 19 | 2 (211.5, 4.96 s, 2) | 0 |
| 20 | 6 (185.5, 5.82 s, 5) | 1 (155.0, 6.69 s, 1) |
| 22 | 5 (212.0, 6.49 s, 1) | 0 |
| 24 | 5 (147.8, 6.30 s, 1) | 1 (206.0, 8.76 s, 0) |
| 25 | 15 (180.8, 5.74 s, 1) | 1 (169.0, 4.01 s, 0) |
| 27 | 3 (204.0, 5.78 s, 1) | 1 (174.0, 5.01 s, 1) |

Counterexamples:

- **Shortest announced series:** dive 10, `t = 25882.80 s`, `run = 63`, `gap = 4.67 s`, `ratio = 1.076`, `prey5 = 0`.
- **Longest abrupt series:** dive 6, `t = 13622.46 s`, `run = 239`, `gap = 5.41 s`, `ratio = 1.001`, `prey5 = 0`.
- **Most active announced pause:** dive 5, `t = 11796.16 s`, `pitch_move = +104.9%`, `run = 140`, `prey5 = 0`.
- **Calmest abrupt pause:** dive 5, `t = 11357.01 s`, `pitch_move = −53.7%`, `run = 183`, `prey5 = 3`.
- **Abrupt pauses with prey echoes in `[-5, 0] s` (5):** dive 5 (`11357.0 s`, n=3), dive 6 (`13831.2 s`, n=3), dive 11 (`28727.0 s`, n=1), dive 20 (`63171.6 s`, n=2), dive 27 (`77909.5 s`, n=3).

## Limits and next step

- **One whale, severe class imbalance:** `sw17_196a` produced **8.6×** more announced (120) than abrupt (14) bottom pauses — more than twice the 3.7:1 ratio in `S429C` (4,771 vs 1,288). That leaves too few abrupt pauses to distinguish zero from T-1767's effect size on movement or pause duration, although the series-length CI (`−11.87%` to `+7.90%`) falls mostly below `S429C`'s `+13.1%`.
- **Pitch-only proxy:** `sw17_196a_dive.mat` lacks `roll`, `head` and `Aw`, so `pitch_move` cannot capture sideways turning or jerk.
- **No listener claim:** this concerns one whale's own biosonar pauses and prey echoes.

**Next decisive test:** run T-1767's fourth plan verbatim on **multiple new tagged sperm whales outside `S429C`/`S06`** with full 3-axis orientation (`roll`, `head`, `Aw`) and at least ~100 abrupt bottom pauses across independent deployments.

## Credit

Click, dive, prey-echo and buzz records: Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen (2020), [Zenodo 3981161](https://zenodo.org/records/3981161) / [Dryad](https://doi.org/10.5061/dryad.tqjq2bvwg), CC0 ([S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c), [S744A](../../SOURCES.md#s744a-azores-click-trains)). No source rows are included here.
