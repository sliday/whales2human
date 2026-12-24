# T-2415 · Does another whale's coda pause or slow a tagged sperm whale's active echolocation?

**Not supported.** Across **34 deduplicated `Focal == 0` codas** on 7 Dominica dates (36 selected rows before removing two `sw091a` copies of `sw091b` codas), **no pause was detected** in the next 10 seconds (**0 of 34**; 0 of 36 rows), giving an equal-date pause excess of **−0.0778** (`−0.0741` on all 36 rows vs. 10.8% in controls, exact one-sided *p* = 1.00). Nor did search clicking reliably slow down: the equal-date matched log-ICI shift was **+0.0258** (`p = .297`; `+0.0277`, 95% bootstrap CI −0.0568 to +0.0973, exact one-sided *p* = .289 on all 36 rows). Controls were matched on depth, vertical speed, and pace for **26 of 36 events** (24 of 34 deduplicated), on pace alone for 9, and unmatched for 1; restricting post hoc to depth-, speed-, and pace-matched events (Tiers 1–2) gives **−0.0574** pause excess and **−0.0061** pace excess. Both endpoints miss their frozen gates, and large pause increases (> ~15–25 pp) or slowdowns (> ~13%) are not supported, while modest effects remain untested.

2026-12-24 · exploratory (reused Dominica dates) · @kviz781 with Antigravity (Gemini) · [#2415](https://github.com/DenisSergeevitch/whales2human/pull/2415) · [frozen plan](../../experiments/coda-echolocation-pause/plan.md) committed before scoring in [`30fe0844c`](https://github.com/kviz781/whales2human/commit/30fe0844c2cd3b4121133ec52aa75edeb3178d5f) · [scorer](../../experiments/coda-echolocation-pause/score.py) · [independent stdlib checker](../../experiments/coda-echolocation-pause/check.py) · [replay](../../experiments/README.md#t-2415--coda-impact-on-active-echolocation).

## Closest results and why we tested this

[T-1623](sonar-wait.md) asked whether another whale's coda delays the *start* of sonar from silence on these same Dominica tags (+15 s, *p* = .24). [T-2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) asked whether another whale's coda increases pauses in steady clicking on the Hawaii towed array, where callers and listeners are separated only by bearing without tags or depth. Here we tested the complementary case on Dominica DTAGs: the tagged whale is **already** steadily echolocating (4+ regular clicks with 0.25–2.50 s intervals in the 10 s before `t0`) when another whale's coda (`Focal == 0` in [S19A](../../SOURCES.md#s19a-retagged-deployment)) arrives at its own tag.

Because most qualifying codas occur during descent (median depths 74–287 m, vertical speeds ~1.1–1.4 m/s), a whale's natural dive-phase drift in click rate is the strongest competing explanation. Every coda was compared against control moments on the **same tag** (at least 60 s from any marked coda) via tiered matching: matched on depth, vertical speed, and pace for 26 of 36 selected rows (Tiers 1–2), on pace alone for 9 (Tier 3), and unmatched for 1 (Tier 4).

## Primary result

Excluding `sw133b` (no `Focal` labels) and `sw115b`/`sw134a` a priori (known S429C vs S06/S19A clock/depth mismatches documented in [T-1623](sonar-wait.md)), and applying the verified [T-429](next-click.md#a-clock-that-is-11-seconds-off) `−11.23` s clock fix to `sw091a` after 6432 s, the frozen selector returned **36 `Focal == 0` rows** across 8 tags, 7 dates, and 11 bouts (`>= 60` s apart; Tiers 17 / 9 / 9 / 1). Review identified that two `sw091a` rows (`8041.20` and `8049.10` s) duplicate `sw091b` (`6040.96` and `6048.86` s) with the same pre-coda click train, leaving **34 deduplicated codas**.

| Endpoint (`[t0, t0 + 10]` s) | Events (dates / bouts) | Raw mean | Matched control mean | Equal-date excess (95% CI) | Exact one-sided *p* | Bout mean | Pooled mean |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **P1 · Pause (deduplicated, 34 codas)** | 34 (7 / 10) | 0.0000 (0/34) | — | **−0.0778** | 1.0000 | — | — |
| **P2 · Log-ICI pace shift (deduplicated, 34 codas)** | 34 (7 / 10) | — | — | **+0.0258** | 0.2969 | — | — |
| P1 · Pause (frozen 36 selected rows) | 36 (7 / 11) | 0.0000 (0/36) | 0.1080 | −0.0741 (−0.1077 to −0.0424) | 1.0000 | −0.0804 | −0.1080 |
| P2 · Log-ICI pace shift (frozen 36 selected rows) | 36 (7 / 11) | −0.0469 | −0.0834 | +0.0277 (−0.0568 to +0.0973) | 0.2891 | +0.0342 | +0.0365 |

Both raw and matched control pace shifts are negative because descending whales speed up their search clicking as they approach deeper foraging layers. Because all observed pause outcomes are 0, the negative P1 excess reflects the baseline control pause rate rather than evidence that codas suppress pausing. Note also that P2's upper bound depends on the interval method (`+0.0973` under the frozen 7-date percentile bootstrap vs. `~+0.132` under a *t*-interval or inverted sign-flip test), so modest slowdowns (up to ~13%) are not excluded.

## Date breakdown (36 selected rows)

| Date | Tags | Events | P1 pause excess | P2 pace excess |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | `sw106b` | 2 | −0.0563 | +0.0114 |
| 2015-03-02 | `sw061b` | 9 | −0.1036 | +0.1198 |
| 2015-03-19 | `sw078c` | 1 | +0.0000 | −0.1715 |
| 2015-03-31 | `sw090b` | 6 | −0.0668 | −0.0390 |
| 2015-04-01 | `sw091a` (2 dup), `sw091b` (12) | 14 | −0.1550 | +0.0060 |
| 2015-04-07 | `sw097a` | 2 | −0.0667 | +0.1346 |
| 2016-05-12 | `sw133a` | 2 | −0.0703 | +0.1325 |

## Pre-specified rival checks and post hoc sensitivities

| Check | Events (dates) | P1 pause excess (*p*) | P2 pace excess (*p*) |
| --- | --- | ---: | ---: |
| Frozen primary (all 36 selected rows) | 36 (7) | −0.0741 (1.0000) | +0.0277 (.2891) |
| Deduplicated (`without_sw091a`, 34 codas) | 34 (7) | −0.0778 (1.0000) | +0.0258 (.2969) |
| **Post hoc: dedup + drop 3 `sw090b` caller-uncertain codas** | **31 (7)** | **−0.0778 (1.0000)** | **+0.0275 (.2969)** |
| **Post hoc: Tiers 1–2 only (depth-, speed-, pace-matched, all rows)** | **26 (6)** | **−0.0574 (1.0000)** | **−0.0061 (.6094)** |
| **Post hoc: Tiers 1–2 only (deduplicated)** | **24 (6)** | **−0.0618 (1.0000)** | **−0.0083 (.6562)** |
| Short post-window (`[t0, t0 + 5]` s) | 36 (7) | −0.0142 (1.0000) | +0.0164 (.3438) |
| Pre-cue placebo (`t0 − 5` s; 5 s vs 5 s) | 30 / 29 (7) | +0.0029 (.5000) | −0.0284 (.6172) |
| No wearer coda in `[t0 − 10, t0]` (`has_f1_pre == 0`) | 35 (7) | −0.0732 (1.0000) | +0.0359 (.2266) |
| Unflagged by shared-click screen (`shared_click == 0`) | 20 (6) | −0.0911 (1.0000) | +0.0597 (.1094) |
| Leave-one-date-out range (dropping each of 7 dates) | 22–35 (6) | −0.0864 to −0.0606 (all 1.0000) | +0.0099 to +0.0609 (.0781 to .4531) |

- **Listener attribution & shared-click caveats:**
  1. **Duplicate `sw091a`/`sw091b` codas:** `sw091a` (`8041.20`, `8049.10` s) and `sw091b` (`6040.96`, `6048.86` s) record the same two codas and pre-coda click train (`−0.0778` / `+0.0258` on the 34 deduplicated codas).
  2. **Uncertain listener on `sw090b`:** The three `sw090b` codas at `28483.74`, `28490.00`, and `28497.15` s match `sw090a`'s own `Focal == 1` codas, and both codas and nearly all pre-coda clicks share the same `−0.057 s` inter-tag lag, so the clicks may belong to the caller (`sw090a`). Dropping them along with the `sw091a` duplicates leaves **31 events** (`P1 = −0.0778`, `P2 = +0.0275`, `p = .297`).
  3. **Depth-matching tiers:** Tier 3 (9 events, mostly near 200 m vs. controls near 650 m) matches pace only and Tier 4 (1 event) matches nothing. Restricting post hoc to Tiers 1–2 (26 events on 6 dates; 24 deduplicated) removes the positive pace drift (`P2 = −0.0061` / `−0.0083`), leaving `P1 = −0.0574` / `−0.0618` with 0 pauses detected.
  4. **Shared-click screen limits (`PAIR_OFFSETS`):** Although `plan.md` lists `106a/b`, `PAIR_OFFSETS` in `score.py` omits `106a/b` because no verified clock offset was available, so **`sw106b` (all of `2014-04-16`) was unscreened**. Moreover, the `±0.15 s` window is broad relative to `0.5–1.0 s` search ICIs (flagging 16 of 36 events, while decoy offsets also flag ~9.5 on average), and among the 20 "unflagged" events, only 8 on 2 dates had partner clicks in the window (6 had no pair in `PAIR_OFFSETS`, 3 fell before the partner's first click, and 3 had an empty partner window).

## Independent verification

An independent pure-Python checker ([`check.py`](../../experiments/coda-echolocation-pause/check.py), stdlib only, no imports from `score.py`, `numpy`, or `pandas`) rebuilt the event selection, control grid, tiered matching, date averages, and exact sign-flip *p*-values directly from the frozen plan and agreed with `score.py` on all 36 selected rows, all tier counts (`17 / 9 / 9 / 1`), both primary date means, and both exact *p*-values to `< 1e-9`.

## Limits and next decisive test

- **Reused dates and low power:** All 7 dates are reused Dominica deployments, and modest pause increases or slowdowns (up to ~13% in pace) are not excluded.
- **Missing annotation is not silence:** Unlisted codas in [S19A](../../SOURCES.md#s19a-retagged-deployment) could fall inside the control pool (`>= 60` s from listed codas), which would dilute a real effect.
- **Next decisive test:** New continuous-audio paired DTAG deployments where the wearer's own echolocation clicks are separated from companion clicks by waveform/angle-of-arrival and all background codas are annotated blindly, providing at least ~50 non-overlapping descent/foraging coda arrivals across 10+ independent dates.

## Sources

- [S19A](../../SOURCES.md#s19a-retagged-deployment): Assayag, Gero, Paradise & Diamant (2026) / DSWP (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605...`).
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales): Marques et al. (2024) supplement `f35af43` / DSWP (`clall.txt`, SHA-256 `26606776...`).
- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024) / Project CETI / DSWP (`DominicaCodas.csv`, SHA-256 `53dd44fb...`, dates only).
