# Two whales match tempo more closely within 5 s than across an episode (answering not separated from shared state)

**Open exploratory lead (extends [T-1560](agreement-scale.md)).** [T-1560](agreement-scale.md) showed that whales in one Dominica episode share the same **kind** of coda mostly at the episode scale (`.516` within 5 s vs `.510` over 15 s away) and noted that *"whales may still adjust tempo or timing to each other."* Applying the same four-scale decomposition to **kind-centered log-tempo** (`ln(mean_ICI) - mean_kind(ln(mean_ICI))`) on [S01](../../SOURCES.md#s01-dominica-dialogues) (`sperm-whale-dialogues.csv`, 13 days, 111 episodes, 2,124 calls; cross-tag deduplicated: 98 episodes, 1,963 calls) and [S19A](../../SOURCES.md#s19a-retagged-deployment) (`14` days, `119` episodes, `1,799` calls) finds a short-timescale (`<= 5 s`) tempo step beyond the `> 15 s` episode baseline: `step_moment = +0.04781 [+0.01579, +0.08279]` on `S01` (`p_perm = 0.001`, post-hoc circular-shift `p_circ = 0.010`, `10/13` days, `LODO [+0.03689, +0.05546]`; cross-tag deduplicated `+0.05228 [+0.01667, +0.09352]`, `9/13` days; same-kind-only `+0.06285 [+0.01027, +0.11709]`) and `+0.06869 [+0.01306, +0.15084]` on `S19A` (`p_perm = 0.001`, `p_circ = 0.020`). **Directional answering is not separated from shared local state or retrospective caller-label splits**; this four-scale distance test is undirected, and the related directional test controlling for prior tempo is [T-34](../failed/rubato-following.md).

2026-12-23 · exploratory (reanalysis on reused S01 and S19A) · @lebedevilya · [#1866](https://github.com/DenisSergeevitch/whales2human/pull/1866) · [Plan](../../experiments/tempo-agreement-scale/plan.md) frozen in `3cc6d386d` before scoring · [Score](../../experiments/tempo-agreement-scale/score.py) · [Check](../../experiments/tempo-agreement-scale/check.py) · [Post-hoc circular-shift check](../../experiments/tempo-agreement-scale/posthoc_falsify.py)

## Four-scale tempo distance (equal-day weighting; lower `|z_i - z_j|` = closer tempo)

| Corpus & measure | Days | Ep | Calls | Moment (`<= 5 s`) | Episode (`> 15 s`) | Same day (other ep) | Other days | `step_moment` (`ep - mom`) [95% CI] | `p_perm` | `step_episode` (`day - ep`) [95% CI] | Moment share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- | ---: |
| **S01 kind-centered** | 13 | 111 | 2,124 | 0.30751 | 0.35532 | 0.48390 | 0.54271 | **`+0.04781 [+0.01579, +0.08279]`** | 0.001 | `+0.12857 [+0.05902, +0.20045]` | 20.3% |
| **S01 cross-tag dedup, kind-centered** | 13 | 98 | 1,963 | 0.29794 | 0.35022 | 0.48556 | 0.52032 | **`+0.05228 [+0.01667, +0.09352]`** | 0.001 | `+0.13534 [+0.05959, +0.21889]` | 23.5% |
| **S01 same-kind only** | 13 | 89 | 1,125 | 0.22235 | 0.28520 | 0.45563 | 0.59910 | **`+0.06285 [+0.01027, +0.11709]`** | 0.001 | `+0.17043 [+0.09726, +0.25588]` | 16.7% |
| S01 cross-tag dedup, same-kind only | 13 | 77 | 1,014 | 0.22266 | 0.28802 | 0.46374 | 0.58408 | `+0.06536 [+0.01077, +0.12283]` | 0.001 | `+0.17572 [+0.09582, +0.27062]` | 18.1% |
| S01 raw `ln(mean_ICI)` | 13 | 111 | 2,124 | 0.37178 | 0.42395 | 0.58348 | 0.68302 | `+0.05217 [+0.00383, +0.10374]` | 0.001 | `+0.15953 [+0.08468, +0.23628]` | 16.8% |
| **S19A kind-centered** | 14 | 119 | 1,799 | 0.27842 | 0.34711 | 0.46728 | 0.49907 | **`+0.06869 [+0.01306, +0.15084]`** | 0.001 | `+0.12017 [+0.03816, +0.20626]` | 31.1% |
| **S19A same-kind only** | 14 | 85 | 860 | 0.20877 | 0.28240 | 0.44680 | 0.55180 | **`+0.07364 [+0.00820, +0.16096]`** | 0.001 | `+0.16439 [+0.06871, +0.26495]` | 21.5% |
| S19A raw `ln(mean_ICI)` | 14 | 119 | 1,799 | 0.36535 | 0.41249 | 0.57419 | 0.65250 | `+0.04713 [-0.02112, +0.13877]` | 0.015 | `+0.16171 [+0.07024, +0.24830]` | 16.4% |

- **Stability:** On `S01` kind-centered, `step_moment` is positive on `10/13` days, call-equal `+0.05354`, and every leave-one-day-out stays between `+0.03689` and `+0.05546`. Removing cross-tag duplicate copies in `S01` (`<= 2 ms` on the same day and `nClicks` across different tags, keeping one copy: `346` of `3,774` calls dropped, leaving `3,428` kept calls and `1,963` eligible calls) yields `+0.05228 [+0.01667, +0.09352]` (`9/13` days, `LODO [+0.03680, +0.05953]`). On `S19A` kind-centered, `10/14` days, call-equal `+0.03924`, leave-one-day-out `[+0.03399, +0.07675]`.
- **Episode and day scales still dominate:** Even though the `< 5 s` step is real, the episode and day scales together hold **79.7%** (`S01`; **76.5%** cross-tag deduplicated) and **68.9%** (`S19A`) of the total excess (`step_episode = +0.12857` on `S01`, `+0.12017` on `S19A`), reinforcing [T-1560](agreement-scale.md)'s rule to benchmark against the episode, not other days.

## Post-hoc circular-shift check (`posthoc_falsify.py`)

- **Within-episode circular-shift null (199 draws, seed `2026`, preserving each caller's own temporal autocorrelation):**
  - `S01`: observed `+0.04781` vs circular-shift null mean `+0.00199`, **`p_circ = 0.010`**.
  - `S19A`: observed `+0.06869` vs circular-shift null mean `-0.00130`, **`p_circ = 0.020`**.
  - So the `< 5 s` tempo closeness is **not** an artifact of slow independent drift by each caller.
- **Review correction (direction):** An earlier draft reported a pooled past-vs-future 5 s `|z_i - z_j|` contrast as evidence of time symmetry. Review showed that `|z_i - z_j|` is identical from both pair endpoints (so planted 10%–100% one-way copying on the same timestamps produces the same near-zero difference), and that contrast has been removed. This four-scale analysis does not separate directional answering from shared local state; see [T-34](../failed/rubato-following.md) for a directional test controlling for the caller's own previous tempo.

## Limits and next decisive test

- **Shared underlying Dominica deployments:** `S01` and `S19A` overlap heavily on 2014–2016 Dominica recordings, so `S19A` is a cross-check of table/bout/duplicate handling, not an independent ocean.
- **Retrospective caller labels:** As in [T-1560](agreement-scale.md), one whale split across two `Whale` labels would create `< 5 s` tempo closeness without interaction between two animals.
- **Next decisive test:** Repeat the `< 5 s` vs `> 15 s` tempo test (plus a directional test controlling for each caller's own previous tempo, as in [T-34](../failed/rubato-following.md)) on **independently localized callers** (e.g. stereo or multi-tag deployments where caller identity is separated acoustically) on untouched encounters.

## Which marks were in before the next start?

[T-2263](../failed/tempo-before-onset.md) reproduced both S01 contrasts.
After screening tag copies, 802 of 2,924 near pairs had an unfinished
earlier call. The contribution from completed calls with a same-role
comparison was +.024255 of +.052283. In a separate first-gap forecast
on the same dates, a quarter step toward the other role's latest
opening lost to repeating the returning role's previous gap on all 13.
