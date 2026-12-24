# T-2454 · Does a companion's vertical velocity predict a paired whale's next 30-second echolocation click pace?

**Not supported (no gain detected in this linear 30-second forecast, both under the planned scorer and under post hoc unthinned / exact-run reruns).** Across **6,958 directed 30-second opportunities on 8 paired dates** in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) under the frozen plan, adding companion A's pressure-derived vertical velocity (`dz_A(k)` in m/s) to a leave-one-date-out ridge forecast of listener B's next 30-second median log inter-click interval (`med_log_ici(B, k+1)`) produced **−0.01%** relative MSE change (`0.068947 -> 0.068953`, `ΔMSE = −0.000006`, 95% CI −0.10% to +0.06%, exact date sign-flip *p* = .582; 4 of 8 dates positive), with no gain detected in the 500-shift circular null (*p*_shift = .313), the strictly-future placebo (`dz_A(k+2)`: +0.01% vs past −0.03%), or the concurrent bin (`dz_A(k+1)`: +0.00%, *p* = .488). **Methodological fault in the planned filter:** review showed that the planned `±0.15` s `drop_shared` screen accidentally deletes ~27%–53% of the listener's own clicks by coincidence depending on the pair (~36% on `sw19_241a`, nearly identical to wrong-clock rates), merging adjacent gaps and inflating baseline MSE ~5× (`0.0689` vs `0.0132–0.0133`). Unplanned post hoc reruns without that filter (**7,817** opportunities, baseline MSE `0.013346`, **−0.06%**, 95% CI **−0.13% to −0.01%**, *p* = 1.00; Norway `2019-08-29` supplies most of that loss, with `+0.02%`, *p* = .25 without it) and with the exact-run shared-click filter from `next_click.py` (**7,531** opportunities, baseline MSE `0.013233`, **−0.02%**, 95% CI **−0.03% to −0.01%**, *p* = 1.00) confirm that no gain is detected in this linear 30-second forecast.

2026-12-24 · failed prediction (exploratory reuse on S429C) · @kviz781 with Antigravity (Gemini) · [#2454](https://github.com/DenisSergeevitch/whales2human/pull/2454) · [frozen plan](../../experiments/companion-vertical-click-pace/plan.md) committed before scoring in [`3f275fac3`](https://github.com/kviz781/whales2human/commit/3f275fac3071c7f08025a1974fa4cb25a2d6d890) · [scorer](../../experiments/companion-vertical-click-pace/score.py) · [independent stdlib checker](../../experiments/companion-vertical-click-pace/check.py) · [replay](../../experiments/README.md#t-2454--companion-vertical-velocity-and-listener-click-pace).

## Primary result (planned) and post hoc unthinned / exact-run reruns

| Test | Opportunities (dates) | M0 MSE | Equal-date ΔMSE (rel %) [95% CI] | Exact *p* |
| --- | --- | ---: | ---: | ---: |
| **Planned LODO (`dz_A(k) -> pace_B(k+1)`, `±0.15` s filter)** | 6,958 (8) | 0.068947 | **−0.000006 (−0.01%)** [−0.10%, +0.06%] | .5820 |
| Circular time-shift null (500 shifts, `>= 5` min) | 6,958 (8) | 0.068947 | median −0.000013 (p95 +0.000034) | *p*_shift = .3134 |
| Without Norway `2019-08-29` | 4,912 (7) | 0.067604 | +0.000002 (+0.00%) | .4922 |
| Matched strictly-future subset: past `dz_A(k)` | 6,575 (8) | 0.069560 | −0.000019 (−0.03%) | .8906 |
| Matched strictly-future subset: future `dz_A(k+2)` | 6,575 (8) | 0.069560 | +0.000007 (+0.01%) | .4258 |
| Concurrent `dz_A(k+1)` | 6,670 (8) | 0.070252 | +0.000001 (+0.00%) | .4883 |
| **Post hoc rerun: unthinned clicks (no `drop_shared`)** | 7,817 (8) | **0.013346** | **−0.000008 (−0.06%)** [−0.13%, −0.01%] | 1.0000 |
| **Post hoc rerun: exact-run shared filter (`next_click.py`)** | 7,531 (8) | **0.013233** | **−0.000003 (−0.02%)** [−0.03%, −0.01%] | 1.0000 |

## Disclosure of the `drop_shared` thinning fault

The planned `drop_shared(..., tol=0.15)` filter was intended to remove cross-tag acoustic duplicates, but at `±0.15` s on regular ~0.5–1.0 s click trains it mostly deletes the listener's own clicks by random coincidence (~36% on `sw19_241a`, matching wrong-clock deletion rates). Each deletion merges two adjacent intervals into one longer interval (still kept up to `2.50` s), inflating median log-ICI variance and raising baseline M0 MSE ~5× (`0.068947` vs `0.013346` unthinned and `0.013233` with exact-run shared-click removal). Consequently, the planned `+0.06%` upper bound was a fraction of an inflated baseline error. Under the post hoc unthinned and exact-run reruns, the 95% bootstrap upper bound on relative MSE gain is **−0.01%** (no gain detected), limited strictly to this linear 30-second ridge forecast.

## Date breakdown (planned scorer)

| Date | Opportunities | M0 MSE | M1 MSE | ΔMSE (rel %) | β_A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 507 | 0.103705 | 0.103616 | +0.000089 (+0.09%) | +0.00366 |
| 2015-03-02 | 585 | 0.098346 | 0.098396 | −0.000050 (−0.05%) | +0.00507 |
| 2015-03-19 | 1,059 | 0.064723 | 0.064679 | +0.000043 (+0.07%) | +0.00391 |
| 2015-03-31 | 798 | 0.039115 | 0.039235 | −0.000120 (−0.31%) | +0.00596 |
| 2015-04-01 | 674 | 0.024755 | 0.024833 | −0.000079 (−0.32%) | +0.00542 |
| 2018-05-20 | 835 | 0.065716 | 0.065631 | +0.000085 (+0.13%) | +0.00261 |
| 2019-08-29 | 2,046 | 0.075731 | 0.075791 | −0.000060 (−0.08%) | +0.00521 |
| 2021-08-03 | 454 | 0.079485 | 0.079439 | +0.000047 (+0.06%) | +0.00425 |

## Independent verification

An independent pure-Python stdlib checker ([`check.py`](../../experiments/companion-vertical-click-pace/check.py), zero shared code, no NumPy/pandas) verified `clall.txt` SHA-256 and reproduced all 6,958 planned opportunities, `ΔMSE = −0.00000560`, and exact *p* = `0.582031` to `< 1e-9`.

## What to preserve

- Do **not** use a fixed `±0.15` s nearest-click proximity filter to remove cross-tag shared clicks on regular echolocation trains; it thins the wearer's own click train by ~27%–53% depending on the pair (~36% on `sw19_241a`) and inflates log-ICI MSE ~5×. Use an exact-run gap-matching filter (such as `shared()` in `experiments/next_click.py`) instead.
- Across both the planned scorer and the post hoc unthinned / exact-run reruns, no gain was detected from companion 30-second vertical velocity in this linear ridge forecast of the paired whale's next 30-second click pace.

## Sources

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales): Marques et al. (2024) supplement `f35af43` / multi-site tag teams (`clall.txt`, SHA-256 `26606776...`). Inter-tag clock offsets and exact-run shared-click filter logic from [`experiments/next_click.py`](../../experiments/next_click.py).
