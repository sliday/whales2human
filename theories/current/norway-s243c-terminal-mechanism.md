# Norway `S243C` Acoustic-Energy & Foraging-Mode Mechanism of `terminal → next_ibi`

- **Status:** Pre-registered mechanism test complete (`2026-12-27`, frozen plan [`557ed4f6e2`](../../experiments/norway-s243c-terminal-mechanism/plan.md)).
- **Owner:** `@sliday` (with Gemini).
- **Verdicts (frozen rules):** **`TIMING_INDEPENDENT_OF_ENERGY`** · **`TAIL_POWERS_UP`** · **`STRATA_MIXED`** · **`ENDING_LEVEL_NULL`**.
- **Scope & listener caveat:** Single tagged male sperm whales (`S101B`/`S243C`); zero recipient, acoustic-exchange, discovery-table, or progress-bar change.

## Context & five-study synthesis

Follows [`research/norway-s243c-click-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s243c-click-subphases) (`log1p_term → log_next_ibi = -0.7063`, `dive -0.4571`; `log1p_ramp → log_pause_pos = +0.1192`), adding [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks)'s `2,064,818` click-level `ppeak` and `sel90` values (`100%` finite across all `28` deployments; `data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`) joined to [`S101B`](../../SOURCES.md#s101b-buzz-tables) (`Data_Sheet_1.ZIP` `2b11e1a8…`, `btab.csv` only, `.Rd` never loaded). Credit Isojunno & Miller (2018), Mark Johnson, Peter Madsen, and the 3S crews/teams.

- **Sample counts:** `3,044` eligible `MAIN` pairs (`28` deps, `23` dates); `2,901` pairs with `>= 2` strictly terminal clicks (`dpp_term`/`ds90_term`); `1,844` pairs with `pausedurl > 0`.
- **Amplitude distributions:** `plat_pp` `med = 159.26 dB` (`p10 = 150.19`, `p90 = 166.95`); `last5_dpp` `med = +3.61 dB` (`p10 = -8.03`, `p90 = +13.26`); `dpp_term` `med = +2.42 dB` (`p10 = -6.26`, `p90 = +11.52`).

## Headline results

### M1 — `H_ENERGY` vs `H_TIMING` (`TIMING_INDEPENDENT_OF_ENERGY`, `attenuation = 8.7%`)

| Model (`log_next_ibi`) | `n` (`fe`) | `log1p_term` (`dep` 95% CI) | `depth_m` (`dep` 95% CI) | `plat_pp` / `plat_s90` | `last5_dpp` / `dpp_term` |
| --- | --- | --- | --- | --- | --- |
| `m1_base` | `3,044` (`ind`) | **`-0.7063`** `[-0.9203, -0.4962]` | **`-0.000691`** `[-0.0011, -0.0002]` | — | — |
| `m1_pp` | `3,044` (`ind`) | **`-0.6446`** `[-0.8533, -0.4528]` | `-0.000239 [-0.0008, +0.0003]` | **`+0.0616`** `[+0.0302, +0.0820]` | `+0.0093 [-0.0043, +0.0207]` |
| `m1_pp_dive` | `2,953` (`dive`) | **`-0.4873`** `[-0.7044, -0.2979]` | `-0.000463 [-0.0011, +0.0004]` | **`+0.0291`** `[+0.0040, +0.0532]` | `+0.0080 [-0.0062, +0.0200]` |
| `m1_s90` | `3,044` (`ind`) | **`-0.6300`** `[-0.8419, -0.4354]` | `-0.000183 [-0.0007, +0.0003]` | **`+0.0776`** `[+0.0428, +0.1008]` | `+0.0098 [-0.0053, +0.0223]` |
| `m1_term_pp` | `2,901` (`ind`) | **`-0.8655`** `[-1.0782, -0.6609]` | — | **`+0.0546`** `[+0.0252, +0.0747]` | `-0.0031 [-0.0226, +0.0129]` |

- **Key side finding:** While click-level energy does **not** explain `log1p_term` (`att = 8.7%`), **`plat_pp` absorbs 65% of Norway's `depth_m → log_next_ibi` gradient** (`-0.000691 → -0.000239`, `m1_s90 -0.000183`) and directly predicts longer search waits (`+0.0616 dB⁻¹ [+0.0302, +0.0820]`, `dive +0.0291 [+0.0040, +0.0532]`) and longer pauses (`ppos_pp_ind +0.0225 [+0.0097, +0.0358]`).

### M2 — Acoustic signature of a long terminal tail (`TAIL_POWERS_UP`)

| Outcome (`fe`) | `n` | `log1p_term` (`dep` 95% CI; `LOIO`) | `depth_m` (`dep` 95% CI) |
| --- | --- | --- | --- |
| **`dpp_term`** (`ind`) | `2,901` | **`+7.1281 dB`** `[+5.4993, +8.6061]`; `LOIO [+6.5527, +7.4312]` | **`+0.006150`** `[+0.0038, +0.0096]` |
| **`dpp_term`** (`dive`) | `2,807` | **`+5.5393 dB`** `[+3.7812, +7.5561]`; `LOIO [+4.6647, +5.7983]` | **`+0.005574`** `[+0.0012, +0.0108]` |
| **`last5_dpp`** (`ind`) | `3,044` | **`+4.2475 dB`** `[+2.3967, +5.9055]`; `LOIO [+3.8817, +4.7204]` | **`+0.005502`** `[+0.0024, +0.0096]` |
| **`ds90_term`** (`ind`) | `2,901` | **`+6.4838 dB`** `[+4.9091, +7.8130]`; `LOIO [+5.9999, +6.7813]` | **`+0.005199`** `[+0.0031, +0.0077]` |

Longer deceleration tails in Norway are **not** fading or trailing off — clicks **power UP by `+5.5` to `+7.1 dB` per log-second** of terminal tail (recovering gain back toward regular search clicks), holding across all 6 sensitivities (`+6.18` to `+7.90 dB`).

### M3 — `buzztype` strata resolve the Norway vs Dominica gap (`STRATA_MIXED`)

| `buzztype` | `eff` (`deps`) | `ibi_pp` `log1p_term` (`dep` 95% CI) | `ibi_pp` `last5_dpp` | `ppos_pp` `log1p_ramp` (`dep` 95% CI) |
| --- | --- | --- | --- | --- |
| **`shallow-sparse`** | `761` (`27`) | **`-0.6874`** `[-0.9617, -0.4352]` | `-0.0003` | **`+0.1326`** `[+0.0358, +0.2592]` |
| **`mid-active`** | `636` (`25`) | **`-0.7688`** `[-1.1989, -0.3403]` | `+0.0033` | `+0.1216 [-0.0328, +0.2474]` |
| **`deep`** | `931` (`18`) | **`-0.1125`** `[-0.4917, +0.5313]` | `-0.0025` | `+0.0755 [-0.0832, +0.3836]` |
| `deep-descent` | `272` (`14`) | `-0.9937 [-2.2490, +0.1334]` | `-0.0251` | `+0.0517 [-0.3309, +0.4157]` |
| `NA` | `434` (`24`) | **`-0.3703`** `[-0.6555, -0.0277]` | `+0.0126` | `-0.0136 [-0.3490, +0.2333]` |

**Major cross-ocean reconciliation:** In Norway's **`deep`** stratum (`931` pairs, `18` deps), `log1p_term → log_next_ibi` is **`-0.1125 [-0.4917, +0.5313]`** — virtually **identical** to Dominica [`S590Z`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) (`3,442` pairs, med depth `686 m`: **`-0.1185 [-0.3453, +0.0848]`**). The aggregate Norway effect (`-0.6446`) is driven by **`shallow-sparse` (`-0.6874`)** and **`mid-active` (`-0.7688`)** foraging modes that are rare/absent in Dominica `S590Z` (`min depth = 324 m`).

### M4 — Direct ending-level effect (`ENDING_LEVEL_NULL`)

`last5_dpp` is null on both `log_next_ibi` (`ind`: `+0.0093 [-0.0043, +0.0207]`, `dive`: `+0.0080 [-0.0062, +0.0200]`) and `log_pause_pos` (`ind`: `-0.0013 [-0.0081, +0.0036]`, `dive`: `-0.0025 [-0.0107, +0.0030]`).

## Sensitivities (all 6 pre-registered checks)

| Check (`n_pairs`) | `m1_pp` `log1p_term` (`dep` CI) | `m1_pp` `last5_dpp` | `m2_dpp` `log1p_term` (`dep` CI) |
| --- | --- | --- | --- |
| `T60` (`3,044`) | `-0.5853 [-0.7954, -0.3805]` | `+0.0097` | **`+7.9024`** `[+6.1983, +9.4866]` |
| `T80` (`3,044`) | `-0.6605 [-0.8955, -0.4368]` | `+0.0086` | **`+6.4072`** `[+4.8612, +7.8708]` |
| `S_NO_CLIP` (`3,017`) | `-0.6791 [-0.9182, -0.4733]` | `+0.0108` | **`+7.1304`** `[+5.4811, +8.5920]` |
| `S_FILT_TRUE` (`1,538`) | **`-1.0986`** `[-1.3833, -0.7591]` | `+0.0087` | **`+7.2294`** `[+5.3949, +9.0065]` |
| `S_DAY_EQ` (`3,044`) | `-0.6381 [-0.8643, -0.4258]` | `+0.0056` | **`+7.2813`** `[+5.6082, +8.8963]` |
| `S_UNWEIGHTED` (`3,044`) | `-0.7423 [-0.9841, -0.5700]` | `+0.0095` | **`+6.1829`** `[+4.4495, +7.8575]` |

## Limitations & next decisive test

1. **Reused `S101B`/`S243C` deployments**; zero listener claim; `plat_pp` reflects received on-tag level (affected by aspect/off-axis orientation as well as source level).
2. **Next decisive test:** Check `S590Z` (Dominica) split by shallow (`< 550 m`) vs deep (`>= 550 m`) dives to test whether Dominica's own shallowest dives shift toward Norway's `shallow-sparse`/`mid-active` `log1p_term → log_next_search (-0.70)` slope, AND test `plat_pp` source-level mediation of `depth_m → log_next_ibi` on an independent tag archive (e.g., Azores `sw17_196a` `buzz.mat`).

## Verification

- Frozen plan commit: `557ed4f6e2` (`experiments/norway-s243c-terminal-mechanism/plan.md`).
- Unit tests: `test_score.py` → **`4/4 OK`** (`0.217s`).
- Independent zero-import verifier: `check.py` → **`CHECKED 10 quantities | MAX ABS DIFF: 5.329e-15`**.
