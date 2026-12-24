# Plan · Do two whales match tempo in the moment (< 5 s) or only at the episode scale?

Frozen before comparing any tempo across callers or time scales on `S01` or `S19A`. Owner `@lebedevilya`. Exploratory reanalysis on reused catalogues (per `AGENTS.md`).

## Question

[T-1560](../../theories/current/agreement-scale.md) showed that whales in one Dominica episode (`S01`) use the same **kind** of coda mostly because of the episode (`.516` within 5 s vs `.510` over 15 s away in the same episode; `.405` other episodes that day; `.391` other days), and explicitly noted: *"Only the kind was tested. Whales may still adjust tempo or timing to each other."*

We run the exact same four-scale decomposition on **tempo** (`ln(mean_ICI)` after removing coda-kind means, plus same-kind-only and raw-tempo checks) on `S01` (`sperm-whale-dialogues.csv`) and cross-check on `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`).

## Data and hygiene

- **Primary (`S01`):** `sperm-whale-dialogues.csv` (SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`). Keep rows with valid `REC` (episode), day key `re.match(r"^(sw\d+)", REC)` (grouping simultaneous tags on the same day together), finite `TsTo`, non-empty `Whale`, `nClicks >= 3`, and all `nClicks - 1` ICIs finite and `>= 15 ms`. Remove `<= 2 ms` near-duplicates within `(REC, nClicks)` (preserving first).
- **Cross-check (`S19A`):** `dswp-2014-2016-retagged-maor-2025.csv` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`). Group days by tag-day `Tag[:-1]` (never raw `Date`, avoiding Hebrew-month strings), remove cross-tag ICI duplicates (`<= 2 ms` within `(tag_day, nClicks)` across different `Tag`s), use `(Tag, Bout)` as episode (falling back to `REC` if `Bout` is empty), and `Whale` as caller.

## Tempo measure (separating tempo from coda kind)

1. For each call `i`, define its rhythm **kind** as `(nClicks, tuple(g > 1.5 * median(gaps) for g in gaps))` (deterministic, requires no external label column).
2. Raw log-tempo: `t_i = ln(mean(ICI_1..ICI_{n-1}))`.
3. **Kind-centered log-tempo (primary):** `z_i = t_i - mean_kind(t)` (subtracting the corpus mean log-tempo of that `kind`).
4. Also run two robustness checks: **(a) same-kind-only pairs** (only comparing `i` and `j` with identical `kind`, using raw `|t_i - t_j|`), and **(b) raw `|t_i - t_j|`** (uncentered).

## Four-scale distance decomposition (lower `|z_i - z_j|` = closer tempo)

A call `i` is eligible if in its episode there is at least one call `j` of **another caller** (`Whale_j != Whale_i`) starting in `(TsTo_i - 5.0, TsTo_i)` (moment) AND at least one call `k` of another caller in the same episode with `|TsTo_k - TsTo_i| > 15.0` (episode), plus at least one call in another episode on the same day. For each eligible call `i`, compute mean `|z_i - z_j|` at four scales:
1. **`d_moment`:** other-caller calls in the same episode with `0 < TsTo_i - TsTo_j <= 5.0 s`.
2. **`d_episode`:** other-caller calls in the same episode with `|TsTo_i - TsTo_j| > 15.0 s`.
3. **`d_day`:** calls in other episodes on the same day.
4. **`d_other_day`:** calls on other days.

Aggregate equally by **day** (each day counts once, matching `T-1560`; also report call-equal weighting). Primary contrasts:
- **`step_moment = d_episode - d_moment`** (positive = immediate 5 s reply is closer in tempo than the rest of the episode).
- **`step_episode = d_day - d_episode`** (positive = episode shares a tempo beyond the rest of the day).
- **`moment_share = step_moment / (d_other_day - d_moment)`** (when `d_other_day - d_moment > 0`).

Uncertainty & null: 999 day-cluster bootstrap 95% CIs (seed `2026`), 999 within-episode tempo-permutation p-value (permuting `z` across calls within each `(episode, caller)` or episode while preserving timestamps), and leave-one-day-out stability.

## Pre-registered decision rule

- **Immediate tempo matching:** On `S01`, `step_moment > 0` with day-bootstrap 95% CI excluding 0, within-episode permutation `p < 0.05`, same positive sign in same-kind-only pairs, and positive under every leave-one-day-out omission.
- **Mostly episode/setting (mirroring `T-1560`):** `step_episode > 0` with 95% CI excluding 0, while `step_moment` fails the immediate-matching rule (95% CI spans 0 or permutation `p >= 0.05`).
- **No tempo convergence / inconclusive:** Otherwise.

## Verification

Independent stdlib-only verifier `check.py` recomputes eligible counts, the four-scale distances, `step_moment`, `step_episode`, same-kind-only `step_moment`, leave-one-day-out bounds, and permutation p-value from `S01` and `S19A` and asserts agreement.
