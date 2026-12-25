# Apparent late-click dose-response collapses to symmetric pre-pause rhythm irregularity (`|log r|`), not a late final gap

**On `S429C` bottom-of-dive pauses (`7,999` pause-terminated series), the negative link between final-gap lateness and next series length passes Primary 1 (`−0.2860`) — but our two built-in controls overturn the "late final click" interpretation:**
- **Not signed lateness — it's a `V`-shape (symmetric jitter):** When signed `ll_last = log(g[e-1]/med_pre)` and symmetric `|ll_last|` enter the **same** within-tag regression (controlling for `log(run_pre)` and `log(g_pause)`), **signed lateness collapses to `−0.0018`** (97.5% CI `−0.4630` to `+0.6537`, `51−/37+` of `88` tags), while **symmetric irregularity `|ll_last|` carries the entire effect at `−0.6140`** (`−1.1179` to `−0.0836`, `60−/28+` of `88` tags, `13` blocks). Even **early** final gaps (`r < 0.98`) precede shorter next series (`−6.20%`, CI `−13.00%` to `+1.13%`), and Azores `sw17_196a` shows the same inverted-U peak at `even` (`221` clicks vs `178` early, `190` announced, `187` very late).
- **Not final-gap specific:** In the joint model with both `ll_last` and the **penultimate gap** `ll_prev = log(g[e-2]/med_prev)`, **Primary 2 (`beta_last − beta_prev`) is `+0.3223`** (`−0.3116` to `+1.0286`, `41−/48+` of `89` tags, `14` blocks) — **reversed direction!** `ll_prev` takes **`−0.4041`** (`−0.8316` to `+0.0090`, `61−/28+` tags) while `ll_last` drops to `−0.0819` (`−0.3627` to `+0.2515`).

**Takeaway:** The `−12%` to `−17%` shorter next series seen when comparing `T-1767`'s announced (`1.05–1.40`) vs. abrupt (`0.98–1.02`) bottom pauses across our prior checks reflects **pre-pause rhythm irregularity / unstable clicking before the pause** (both early and late gaps, and penultimate gaps too) — *not* a special signal of a single late final click.

2026-12-25 · @sliday with Gemini · Exploratory dose-response & control check on reused `S429C` tags; directional out-of-archive check on `sw17_196a` · Follow-up to [`research/buzz-or-pause-after`](https://github.com/sliday/whales2human/tree/research/buzz-or-pause-after), [`research/dive-stage-next-length`](https://github.com/sliday/whales2human/tree/research/dive-stage-next-length), [`research/next-length-matched`](https://github.com/sliday/whales2human/tree/research/next-length-matched), and [T-1767](late-click.md) · [Frozen plan](../../experiments/lateness-dose-response/plan.md) (`9b15001c4`) · [Replay](../../experiments/README.md#lateness-dose-response)

## Closest studies and scope

Our prior checks on `S429C` compared two discrete `T-1767` bins (`1.05 < r < 1.40` vs. `|log r| < log(1.02)`) and found shorter next series after announced pauses even after matching `run_pre`, `z_e`, `bot_frac`, `g_pause`, and excluding buzzes (`−14.07%` pause-end, `−9.69%` adding `g_pause ±25%`). This test checks whether that effect is (1) a **continuous signed-lateness dose-response** across all `7,999` pause-terminated bottom pauses, and (2) **specific to the final gap** `g[e-1]` versus the penultimate gap `g[e-2]` and symmetric jitter `|log r|`.

Because it reuses the same `S429C` tags (`26606776...`, `7,559,858` rows, `150` tags, `17` `tag[:4]` blocks; Marques et al. and original tagging teams), **this is exploratory, not independent confirmation.** Single-whale biosonar timing only; no caller/recipient assignment or listener claim.

## Primary results (`S429C`, pause-terminated, Bonferroni 97.5% block CIs)

Of `9,421` bottom-of-dive pauses (`e > 7`, `run_pre >= 21`, `g >= 3.0 s`, `dmax >= 300 m`, `z >= 0.8 * dmax`, `|vspeed| < 0.5 m/s`, `10,425` dup `sss` dropped), **`7,999`** were pause-terminated (`end_kind == "pause"`).

| Primary test (within-tag OLS controlling for `log_run`, `log_gp`) | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Blocks | Pauses | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **P1 `beta_last_adj`** (`\|ll_last\| <= log 2`) | **−0.2860** | **−0.4897 to −0.0637** | −0.3624 to −0.2149 | **63− / 26+ (89)** | 14 | 7,483 | **continuous negative dose-response** |
| **P2 `beta_last − beta_prev`** (joint model) | **+0.3223** | **−0.3116 to +1.0286** | +0.1590 to +0.4433 | **41− / 48+ (89)** | 14 | 7,452 | **undecided** (reversed sign) |

All `10,000` bootstrap draws were defined (`random.Random(1767)`). An independent plain-Python Gaussian-elimination checker ([`check.py`](../../experiments/lateness-dose-response/check.py), zero NumPy/score imports) reproduced `pause_end = 7,999`, `P1`, and `P2` identically to four decimal places.

## Diagnostics: why `|ll_last|` and `ll_prev` overturn the signed final-gap reading

| Diagnostic (`S429C`, no vote) | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Blocks | Pauses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `P1 beta_log_run` | +0.2446 | +0.1983 to +0.3034 | +0.2318 to +0.2526 | 13− / 76+ (89) | 14 | 7,483 |
| `P1 beta_log_gp` | +0.1643 | +0.0169 to +0.2556 | +0.1357 to +0.1952 | 19− / 70+ (89) | 14 | 7,483 |
| `P2 beta_last` (joint w/ `ll_prev`) | −0.0819 | −0.3627 to +0.2515 | −0.1455 to −0.0120 | 51− / 38+ (89) | 14 | 7,452 |
| `P2 beta_prev` (joint w/ `ll_last`) | **−0.4041** | −0.8316 to +0.0090 | −0.4888 to −0.3045 | **61− / 28+ (89)** | 14 | 7,452 |
| **Jitter model `beta_ll_last` (signed)** | **−0.0018** | −0.4630 to +0.6537 | −0.2568 to +0.1098 | 51− / 37+ (88) | 13 | 7,457 |
| **Jitter model `beta_\|ll_last\|` (V-shape)** | **−0.6140** | **−1.1179 to −0.0836** | −0.7146 to −0.4165 | **60− / 28+ (88)** | 13 | 7,457 |
| All-endings `beta_last_adj` | −0.2169 | −0.4975 to +0.0513 | −0.3128 to −0.1532 | 75− / 39+ (114) | 15 | 9,003 |
| All-endings `beta_last − beta_prev` | +0.3304 | −0.3920 to +0.9539 | +0.1087 to +0.4588 | 58− / 56+ (114) | 15 | 8,954 |
| Untrimmed pause-end `beta_last_adj` | −0.2756 | −0.4535 to −0.0687 | −0.3467 to −0.2138 | 65− / 24+ (89) | 14 | 7,529 |

## 6-bin profile (`S429C` pause-end, tag-averaged vs. `even` `[0.98, 1.02]`)

| Bin (`r_last = g[e-1] / med_pre`) | Estimate vs. `even` | 97.5% block CI | Tags (`− / +`) | `n_bin` / `n_raw` |
| --- | ---: | ---: | ---: | ---: |
| `early` (`< 0.98`) | **−6.20%** | −13.00% to +1.13% | 38− / 30+ (68) | 1,560 / 1,847 |
| `even` (`0.98–1.02`) | ref (`0%`) | — | — | `n_raw = 1,165` |
| `mild_late` (`1.02–1.05`) | −6.33% | −11.80% to −0.15% | 37− / 28+ (65) | 800 / 917 |
| `announced` (`1.05–1.40`) | −11.82% | −19.60% to −1.02% | 51− / 17+ (68) | 3,112 / 3,740 |
| `very_late` (`1.40–2.00`) | −17.33% | −27.77% to −7.99% | 40− / 14+ (54) | 248 / 299 |
| `extreme_late` (`> 2.00`) | −19.40% | −33.48% to −1.63% | 11− / 8+ (19) | 28 / 31 |

The positive tail extends farther than the negative tail (`1.40–2.00` vs. `< 0.98`), which is why a linear slope on signed `ll_last` looked negative (`−0.2860`) — once `|ll_last|` is added, the linear signed term vanishes (`−0.0018`).

## Block breakdown (`P1` / `P2`)

| Block | `P1 beta_last_adj` (`tags`) | `P2 beta_last − beta_prev` (`tags`) |
| --- | ---: | ---: |
| `pm10` | −0.1917 (7) | −1.0954 (7) |
| `pm13` | −0.4403 (2) | −3.4769 (2) |
| `sw01` | −0.3466 (4) | +3.7924 (4) |
| `sw02` | +0.2553 (11) | +0.7056 (11) |
| `sw03` | −0.3121 (11) | +1.3228 (11) |
| `sw09` | −1.9703 (1) | −1.8846 (1) |
| `sw14` | −0.5558 (7) | −0.2274 (7) |
| `sw15` | −0.6105 (16) | +0.1002 (16) |
| `sw16` | −0.5449 (5) | +0.3426 (5) |
| `sw17` | +0.3082 (3) | +2.7261 (3) |
| `sw18` | −1.1582 (1) | +0.1863 (1) |
| `sw19` | −0.1291 (8) | −0.1458 (8) |
| `sw20` | +0.0271 (5) | +0.5718 (5) |
| `sw21` | −0.2173 (8) | −0.5097 (8) |

11 of 14 blocks are negative for `P1` (exceptions: `sw02`, `sw17`, `sw20`); 8 of 14 blocks are positive for `P2` (opposite the final-gap-specific prediction).

## Out-of-archive directional check (`sw17_196a`, Azores 2017, 1 whale, no vote)

`n_all = 178` pause-terminated bottom pauses (`n_p1 = n_p2 = 177`):
- `beta_last_adj = +0.0272` (`beta_run = +0.3791`, `beta_gp = −0.0422`).
- Joint model: `beta_last = −0.0445`, `beta_prev = +0.1245`, `diff = −0.1690`.
- Pooled medians (`clicks`): `early 178.0` (`n = 22`), **`even 221.0` (`n = 11`)**, `mild_late 200.5` (`n = 8`), `announced 190.0` (`n = 107`), `very_late 187.0` (`n = 29`), `extreme_late 258.0` (`n = 1`) — the same inverted-U peak at `even`.

## Limits and next step

- **Resolves the `S429C` `next_length` line of inquiry cleanly:** do not run more reused `S429C`-only splits of `1.05–1.40` vs. `±2%`. The phenomenon is **general pre-pause click-rate irregularity / bout fragmentation** (`|ll_last|` `−0.6140` vs. signed `−0.0018`, plus penultimate `ll_prev` `−0.4041`), not a unique signal of the final late click.
- **Note on `T-1767` itself:** this tests what happens *after* a pause (`next_len`), **not** `T-1767`'s original claim that late clicks precede *pauses* more often than even clicks. `T-1767` stands as written.
- **Next step:** pivot to either **`S06` IMU posture/turning data** (checking whether pre-pause rhythm irregularity `|ll|` tracks turning/maneuvering or prey-search fragmentation) or a fresh open question from the repository's [question guides](README.md#start-with-a-question).
- **No listener claim:** single-whale biosonar timing only.

## Credit

- `S429C`: Tiago A. Marques and collaborators with the original tagging teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)).
- `sw17_196a`: Pernille Tønnesen, Peter T. Madsen, and collaborators ([S744A](../../SOURCES.md#s744a-azores-click-trains), [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)). No source rows redistributed.
