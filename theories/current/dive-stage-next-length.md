# Shorter next series survives depth and bottom-stage matching on `S429C`; clean pace shift turns undecided

**On `S429C` bottom-of-dive pauses, announced and abrupt pauses happen at nearly identical depths and bottom-phase stages (`z_e +1.26 m`, `bot_frac +0.0088`, `rem_bot −9.4 s`).**
- **Primary 1 (`next_length`, 3D matched on `run ±25%`, `z ±75 m`, `bot_frac ±0.15`):** the series *after* an announced pause is **13.76% shorter** (97.5% block CI **`−19.98%` to `−4.99%`**, `43−/16+` of `59` tags, `12` blocks, `773` pairs) — and **`−12.64%`** (`−18.66%` to `−4.31%`, `755` pairs) when restricted strictly to interior bottom-phase series that finish before ascent. **Verdict: `survives dive-stage matching`.** *Caveat:* 4D matching adding pause duration (`−8.35%`, `−17.62%` to `+3.95%`), tighter 3D matching (`−11.31%`, `−21.28%` to `+1.33%`), and within-dive matching (`−7.26%`, `−15.07%` to `+1.88%`) keep negative point estimates but cross zero, and the single out-of-archive Azores whale (`sw17_196a`, `14` abrupt pauses) is `+0.21%` unmatched / `+13.18%` run-matched.
- **Primary 2 (`clean_pace_shift` `log(post / early)`, 3D matched):** **`+0.0222`** (97.5% block CI **`−0.0082` to `+0.0632`**, `21−/38+` of `59` tags, `12` blocks, `768` pairs; `6/12` blocks negative, `sw17` alone `+0.3080` across `2` tags). **Verdict: `undecided`.**

2026-12-25 · @sliday with Gemini · Exploratory rival check on reused `S429C` tags; directional out-of-archive check on `sw17_196a` · Follow-up to [`research/next-length-matched`](https://github.com/sliday/whales2human/tree/research/next-length-matched), [`research/after-two-pauses`](https://github.com/sliday/whales2human/tree/research/after-two-pauses), and [T-1767](late-click.md) · [Frozen plan](../../experiments/dive-stage-next-length/plan.md) (`81acadf48`, pre-scoring coding note `35a6820fe`) · [Replay](../../experiments/README.md#dive-stage-next-length)

## Closest studies and scope

This tests the strongest rival left open by [`research/next-length-matched`](https://github.com/sliday/whales2human/tree/research/next-length-matched) (`5a6daa227`, contributor branch): whether **hydrostatic pressure / depth** (`z_e`, cf. [T-1767 fifth plan](../../experiments/late-click/plan-5.md)) or **dive stage / remaining bottom time** (`bot_frac`, `rem_bot`, bottom-phase truncation) explains why announced pauses (last gap 5–40% late) precede shorter next series (`−16.86%` run-matched) and slightly slower post-pause pace (`+0.0325` with unselected baseline `g[e-16:e-11]`) than abrupt pauses (last gap within ±2%).

Both leads originated on these same `S429C` tags (`26606776...`, `7,559,858` rows, `150` tags, `17` `tag[:4]` blocks; Marques et al. and original tagging teams), so **this is an exploratory rival check, not independent confirmation.** Single-whale biosonar timing only; no caller/recipient assignment or listener claim.

## Covariate balance before matching (`S429C`, announced − abrupt)

Of `4,774` announced and `1,288` abrupt bottom-of-dive pauses (`10,425` duplicate `sss` dropped):

| Variable | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Pauses (`ann / abr`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `z_e` (m) | +1.26 | −6.88 to +8.38 | −0.69 to +3.27 | 37− / 39+ (76) | 3,703 / 1,197 |
| `z_norm` (`z_e / dmax`) | −0.0050 | −0.0103 to −0.0004 | −0.0061 to −0.0034 | 41− / 35+ (76) | 3,703 / 1,197 |
| `elapsed_bot` (s, causal) | +15.4 | −21.9 to +54.1 | +8.9 to +24.6 | 36− / 40+ (76) | 3,703 / 1,197 |
| `rem_bot` (s, non-causal) | −9.4 | −40.3 to +14.5 | −18.1 to −5.0 | 46− / 30+ (76) | 3,703 / 1,197 |
| `bot_frac` (non-causal) | +0.0088 | −0.0080 to +0.0284 | +0.0061 to +0.0148 | 29− / 47+ (76) | 3,703 / 1,197 |
| `next_in_bottom` (prob.) | +0.0066 | −0.0082 to +0.0198 | +0.0021 to +0.0088 | 31− / 28+ (76) | 3,604 / 1,161 |
| `next_trunc_dive` (prob.) | −0.0081 | −0.0239 to +0.0066 | −0.0120 to −0.0043 | 16− / 19+ (76) | 3,604 / 1,161 |
| `g_pause` (s) | −1.57 | −5.05 to +1.42 | −2.18 to −0.06 | 54− / 22+ (76) | 3,703 / 1,197 |

Announced pauses are *not* meaningfully deeper or closer to leaving the bottom phase; the only consistent imbalance is slightly *shorter* pause duration (`g_pause`, `54−/22+` tags, CI crossing zero).

## Primary and sensitivity results (`S429C`, announced − abrupt)

### 1. Next series length (`log(next_run)`)

| Comparison | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Blocks | Pairs / pauses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Primary 1: 3D matched** (`run ±25%, z ±75 m, bot_frac ±0.15`) | **−13.76%** | **−19.98% to −4.99%** | −14.85% to −10.71% | **43− / 16+ (59)** | 12 | 773 pairs |
| Interior-bottom unmatched | −11.17% | −18.42% to −4.29% | −12.15% to −6.85% | 53− / 20+ (73) | 12 | 3,442 / 1,117 |
| Interior-bottom 3D matched | **−12.64%** | **−18.66% to −4.31%** | −13.87% to −9.75% | 42− / 17+ (59) | 12 | 755 pairs |
| Causal-only 3D matched (`run, z, elapsed_bot ±300 s`) | −13.54% | −21.36% to −2.63% | −14.92% to −9.62% | 44− / 18+ (62) | 12 | 809 pairs |
| 4D matched (`run, z, bot_frac, g_pause ±25%`) | −8.35% | −17.62% to +3.95% | −10.51% to −3.44% | 26− / 14+ (40) | 12 | 435 pairs |
| Tight 3D matched (`run ±20%, z ±50 m, bot_frac ±0.10`) | −11.31% | −21.28% to +1.33% | −13.14% to −6.29% | 30− / 15+ (45) | 12 | 547 pairs |
| Within-dive (`≥1` dive/tag, `514` dives) | −7.26% | −15.07% to +1.88% | −8.78% to −3.98% | 76− / 39+ (115) | 16 | 2,973 / 1,190 |
| Within-dive (`≥3` dives/tag, `464` dives) | −8.72% | −17.00% to +1.67% | −9.80% to −3.82% | 50− / 27+ (77) | 13 | 2,731 / 1,106 |

Post-match balance for Primary 1: `z_e = −1.72 m`, `bot_frac = +0.0029`, `rem_bot = +6.3 s`, `elapsed_bot = +17.1 s`, `log_run = +0.0243`, `log_gp = −0.1266`.

### 2. Clean pace shift (`log(post / early)`, unselected baseline `g[e-16:e-11]`)

| Comparison (`log` units) | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Blocks | Pairs / pauses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Primary 2: 3D matched** (`run ±25%, z ±75 m, bot_frac ±0.15`) | **+0.0222** | **−0.0082 to +0.0632** | +0.0122 to +0.0289 | **21− / 38+ (59)** | 12 | 768 pairs |
| Causal-only 3D matched (`run, z, elapsed_bot ±300 s`) | +0.0220 | −0.0075 to +0.0634 | +0.0133 to +0.0278 | 28− / 34+ (62) | 12 | 804 pairs |
| 4D matched (`run, z, bot_frac, g_pause ±25%`) | +0.0220 | −0.0177 to +0.0740 | +0.0094 to +0.0308 | 17− / 22+ (39) | 12 | 429 pairs |
| Tight 3D matched (`run ±20%, z ±50 m, bot_frac ±0.10`) | +0.0193 | −0.0190 to +0.0808 | +0.0026 to +0.0282 | 19− / 25+ (44) | 12 | 538 pairs |
| Within-dive (`≥1` dive/tag, `512` dives) | +0.0554 | +0.0176 to +0.1012 | +0.0467 to +0.0633 | 50− / 65+ (115) | 16 | 2,952 / 1,183 |
| Within-dive (`≥3` dives/tag, `460` dives) | +0.0336 | +0.0022 to +0.0856 | +0.0205 to +0.0406 | 33− / 43+ (76) | 12 | 2,700 / 1,096 |

Post-match balance for Primary 2: `z_e = −1.88 m`, `bot_frac = +0.0028`, `rem_bot = +6.5 s`, `elapsed_bot = +17.0 s`, `log_run = +0.0242`, `log_gp = −0.1262`.

All `10,000` bootstrap draws were defined (`random.Random(1767)`). An independent plain-Python implementation ([`check.py`](../../experiments/dive-stage-next-length/check.py)) matched `score.py` identically on every count, primary estimate, CI limit, and balance diagnostic (`P1 −13.76%`, `interior −12.64%`, `P2 +0.0222`).

## Block breakdown (Primary 1 / Primary 2)

| Year-prefix block | `next_len_3d` (`tags`) | `clean_pace_3d` (`tags`) |
| --- | ---: | ---: |
| `pm10` | −11.55% (7) | −0.0272 (7) |
| `sw01` | −3.60% (2) | −0.0349 (2) |
| `sw02` | −12.47% (6) | +0.0111 (6) |
| `sw03` | −26.53% (5) | −0.0257 (5) |
| `sw14` | +9.42% (3) | −0.0338 (3) |
| `sw15` | −22.85% (14) | +0.0228 (14) |
| `sw16` | −33.03% (3) | −0.0233 (3) |
| `sw17` | +3.24% (2) | +0.3080 (2) |
| `sw18` | −9.83% (2) | +0.0986 (2) |
| `sw19` | −6.38% (7) | +0.0678 (7) |
| `sw20` | +8.97% (3) | −0.0008 (3) |
| `sw21` | −10.36% (5) | +0.0398 (5) |

For Primary 1 (`next_len_3d`), **9 of 12 blocks are negative** (exceptions: `sw14` `+9.42%` [3 tags], `sw17` `+3.24%` [2 tags], `sw20` `+8.97%` [3 tags]). For Primary 2 (`clean_pace_3d`), **6 of 12 blocks are negative**, and `sw17` (`+0.3080`, 2 tags) pulls the overall mean up (`LODO` drops to `+0.0122` without `sw17`).

## Out-of-archive directional check (`sw17_196a`, Azores 2017, 1 whale, no vote)

| Metric | Estimate | 95% CI | Sample |
| --- | ---: | ---: | --- |
| `next_len` unmatched | +0.21% | −21.14% to +42.13% (dive CI) | 120 / 14, 21 dives |
| `next_len` run-matched (`±25%`) | +13.18% | −15.22% to +60.04% (pair CI) | 14 pairs |
| `clean_shift` `log(post / early)` | +0.0634 | −0.0652 to +0.2004 (dive CI) | 120 / 14, 21 dives |
| `denom_bias` `log(pre / early)` | +0.0760 | −0.0317 to +0.2012 (dive CI) | 120 / 14, 21 dives |
| `z_e` balance (m) | −5.42 | −32.48 to +24.04 (dive CI) | 120 / 14, 21 dives |
| `bot_frac` balance | −0.0070 | −0.1457 to +0.1460 (dive CI) | 120 / 14, 21 dives |

With only `14` abrupt pauses on a single whale, `sw17_196a` is far too sparse to confirm or refute either effect; it does **not** reproduce the negative `next_length` point estimate seen in `S429C`.

## Limits and next decisive test

- **Still exploratory on reused `S429C` tags.**
- **Pause-duration confounding stays partly open:** Primary 1 passes our 3D rule (`−13.76%`), yet post-match `log_gp = −0.1266` shows announced pauses remain shorter even after 3D matching. Adding pause duration (`4D`) reduces `next_length` to `−8.35%` (`−17.62%` to `+3.95%`, `40` tags, `435` pairs).
- **Primary 2 (`clean_pace_shift`) is undecided after 3D matching** (`+0.0222`, CI `−0.0082` to `+0.0632`, `6/12` blocks negative, `sw17`-sensitive).
- **Next decisive test:** multi-whale tagged sperm whales **outside `S429C`** with depth and click times (and ideally IMU posture + prey echoes) to test whether run-matched `next_length` generalizes beyond `S429C` — and within `S429C`, check whether `g_pause` duration itself (holding pause class fixed) predicts `next_length`, or whether `next_length` is driven by buzz interruptions / prey encounters inside the bottom phase.
- **No listener claim:** single-whale biosonar timing only.

## Credit

- `S429C`: Tiago A. Marques and collaborators with the original tagging teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)).
- `sw17_196a`: Pernille Tønnesen, Peter T. Madsen, and collaborators ([S744A](../../SOURCES.md#s744a-azores-click-trains), [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)). No source rows are redistributed here.
