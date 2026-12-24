# Pre-registered Plan: Multi-Window Tempo Agreement (`0–5 s`, `5–10 s`, `10–15 s`, `> 15 s`) on S01 and S19A

- **Status:** Exploratory follow-up to [T-1866](../../theories/current/tempo-agreement-scale.md) and [T-1560](../../theories/current/agreement-scale.md) on reused Dominica catalogues [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment).
- **Date frozen:** 2026-12-23 (committed before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

[T-1866](../../theories/current/tempo-agreement-scale.md) found that kind-centered log-tempo (`ln(mean_ICI) - mean_kind(ln(mean_ICI))`) under different caller labels is closer within `0–5 s` than beyond `15 s` in the same episode (`+0.04781` on `S01`; `+0.05228` cross-tag deduplicated; `+0.06869` on `S19A`). Review on `#1866` noted that `5–10 s` pairs may also be closer than `> 15 s`, and that `0–5 s` may not be reliably closer than `5–15 s` — implying local tempo co-variation over roughly `15 s` rather than a `5 s`-specific immediate reply.

This pre-registered follow-up scores the lag windows side by side under a consistent **keep-one-copy** cross-tag deduplication rule on both `S01` and `S19A`, explicitly reports within-`(episode, caller)` permutation null means alongside observed steps, and directly tests whether `0–5 s` beats `5–15 s` on matched calls.

## Pinned Inputs (never redistributed)

1. `S01`: `sperm-whale-dialogues.csv` — SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
2. `S19A`: `dswp-2014-2016-retagged-maor-2025.csv` — SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.

*(Note: `S01` and `S19A` share underlying 2014–2016 Dominica deployments; `S19A` is a table/retagging cross-check, not an independent ocean.)*

## Consistent Eligibility & Keep-One-Copy Deduplication

- Require finite `TsTo`, non-empty `Whale` (excluding `na`, `#n/a`), integer `nClicks >= 3`, and `ICI1..ICI_{nClicks-1}` all finite and `>= 0.015 s`.
- Coda duration: `dur = sum(ICI1..ICI_{nClicks-1})`; raw tempo `ln(mean_ICI)`; kind `(nClicks, tuple(g > 1.5 * median(gaps)))`; kind-centered tempo `z = raw_tempo - mean_kind(raw_tempo)` computed across kept calls in each corpus.
- **`S01` primary (keep-one-copy cross-tag dedup):**
  - Day key: `sw\d+` prefix of `REC` (lowercased); tag key: `sw\d+[a-z]` prefix of `REC` (lowercased); episode key: `REC`.
  - Drop within-`REC` copies (`<= 2 ms` max ICI diff for same `(REC, nClicks)`), then drop cross-tag copies (`<= 2 ms` max ICI diff for same `(day, nClicks)` across a different tag, keeping the first occurrence).
- **`S19A` primary (keep-one-copy cross-tag dedup):**
  - Day key: `Tag[:-1]` (lowercased, avoiding mixed Hebrew/dd-mm-yyyy date strings); tag key: `Tag` (lowercased); episode key: `f"{Tag}:{Bout}"` if `Bout` non-empty else `REC` or `Tag`.
  - Drop within-`Tag` copies (`<= 2 ms` max ICI diff for same `(Tag, nClicks)`), then drop cross-tag copies (`<= 2 ms` max ICI diff for same `(day, nClicks)` across a different tag, keeping the first occurrence).

## Lag Windows & Primary / Secondary Comparisons

For each target call $i$ and other-caller (`Whale_j != Whale_i`) neighbor $j$ in the same episode (`ep_j == ep_i`), let $\Delta t = t_i - t_j$ and distance $d(i, j) = |z_i - z_j|$:

1. **Per-window step against the same `> 15 s` episode baseline** (calls having $\ge 1$ neighbor in the target window AND $\ge 1$ other-caller neighbor with $|t_i - t_j| > 15\text{ s}$, equal-day weighted):
   - `W_0_5`: `0 < Δt <= 5 s`
   - `W_5_10`: `5 < Δt <= 10 s`
   - `W_10_15`: `10 < Δt <= 15 s`
   - `W_5_15`: `5 < Δt <= 15 s`
   - `W_1_5` (near-simultaneous exclusion sensitivity): `1 < Δt <= 5 s`
   - `W_0_5_postend` (non-overlapping sensitivity): `0 < Δt <= 5 s` AND `t_i >= t_j + dur_j`
   - For each window $W$, score $\text{step}(W) = \bar{d}_{\text{ep}>15} - \bar{d}_W$ (positive = closer than episode baseline).
2. **Primary immediate-specificity test (matched calls):**
   - Restrict to calls that have $\ge 1$ neighbor in `0–5 s`, $\ge 1$ neighbor in `5–15 s`, AND $\ge 1$ neighbor in `> 15 s`.
   - Score $\text{step}_{\text{imm}} = \bar{d}_{5\text{--}15} - \bar{d}_{0\text{--}5}$ (positive = `0–5 s` is closer than `5–15 s`).
   - Also report the matched-call `1–5 s` vs `5–15 s` contrast (`step_imm_1_5`) and post-end `0–5 s` vs `5–15 s` contrast (`step_imm_postend`).

## Inference & Decision Rule

- **Day-cluster bootstrap (`B = 1000`, seed `20261223`):** resample eligible days with replacement to obtain 95% percentile CIs for every window step and matched contrast.
- **Within-`(episode, caller)` permutation null (`B = 999`, seed `20261223`):** shuffle `z` values within each `(episode, caller)` group (preserving caller composition across lag windows). Report **observed step, permutation null mean, null-adjusted excess (`obs - null_mean`), and two-sided $p_{\text{perm}}$** (testing $|\text{perm} - \text{null\_mean}| \ge |\text{obs} - \text{null\_mean}|$, plus raw $|\text{perm}| \ge |\text{obs}|$).
- **Pre-registered verdict on `5 s` specificity:**
  - `IMMEDIATE_5S_SPECIFIC` if on matched calls $\text{step}_{\text{imm}} > +0.02$, 95% day-bootstrap CI excludes `0` above, and null-adjusted excess $> +0.01$ with $p_{\text{perm}} < 0.05$ in **both** `S01` and `S19A`.
  - `BROAD_15S_LOCAL` if both `W_0_5` and `W_5_15` beat `> 15 s` (95% CIs exclude `0` above in both corpora) while `step_imm` fails the `IMMEDIATE_5S_SPECIFIC` bar.
  - `INCONCLUSIVE` otherwise.

## Independent Verification

A standalone stdlib `check.py` (zero imports from `score.py`) will verify SHA-256 digests, keep-one-copy row counts, every window step (`W_0_5`, `W_5_10`, `W_10_15`, `W_5_15`, `W_1_5`, `W_0_5_postend`), matched contrasts (`step_imm`, `step_imm_1_5`, `step_imm_postend`), permutation null means and p-values, and day-bootstrap CIs against `results.json`.
