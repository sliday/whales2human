# Dominica `S590Z` Cross-Ocean Test of Norway `S101B` `ramp → pause` & `terminal → search` Asymmetry

- **Status:** Pre-registered cross-ocean confrontation complete (`2026-12-27`, frozen plan [`2844e6ba42`](../../experiments/s590z-search-interval-transfer/plan.md)).
- **Owner:** `@sliday` (with Gemini).
- **Verdicts (frozen rules):** **`TERM_SEARCH_NULL_OR_REVERSED`** · **`RAMP_PAUSE_NULL_OR_REVERSED`** · **`SEARCH_PHASES_MIXED`** · **`TRUE_DIVE_FE_NULL`**.
- **Scope & listener caveat:** Single tagged whales (`S590Z`, `20` individuals / `243` **true** dives; `D001..` deployment IDs never deanonymized); zero recipient, exchange, discovery-table, or progress-bar change.

## Context & parent results

Directly tests the two new Norway `S101B` findings from [`research/norway-s101b-ltab-subphases`](https://github.com/sliday/whales2human/tree/research/norway-s101b-ltab-subphases) (`ramp_s` extends positive pause `+0.1458`, `term_s` shortens post-pause search `-0.9624`, pseudo-dive FE flips `dur→dur` `+0.1212 → -0.1423`) back on **Dominica `S590Z`** ([`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes), Zaffina et al. 2026, CC BY 4.0, `buzz_events.csv`, SHA-256 `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a`), sharing **zero encounters** with Norway.

## Sample & accounting verification

- `3,686` raw buzzes (`20` individuals, `243` true dives). Exclusions: `243` `last_in_dive`, `1` `na_or_nonpos`, `0` `nonpos_search` → **`3,442` eligible intra-dive pairs** (`20` individuals, `243` dives; all `3,442` also enter `R4` with `>= 2` pairs/dive).
- Exact additive phase identity: `ramp_up_duration_s + plateau_duration_s + terminal_duration_s == buzz_duration_s` (`med = 0.000e+00`, `max = 7.105e-15`). Zero zeros in `ramp`, `plat`, `term`, `post_buzz_pause_s`, or `next_search_s = (buzz_start_{k+1} - buzz_end_k) - post_buzz_pause_s`.

## Cross-ocean verdict table (Dominica `S590Z` vs Norway `S101B`)

| Axis | Frozen verdict | Dominica `S590Z` (`3,442` pairs, `20` ind, `243` true dives) | Norway `S101B` benchmark (Iter 66) |
| --- | --- | --- | --- |
| **R1 (`log1p_term → log_next_search`)** | **`TERM_SEARCH_NULL_OR_REVERSED`** | `ind`: `-0.1627 [-0.3633, +0.0195]`; `dive`: `-0.1185 [-0.3453, +0.0848]` (`LOIO [-0.1893, -0.0790]`) | **`-0.9624 [-1.2355, -0.6879]`** |
| **R2 (`log1p_ramp → log_pause`)** | **`RAMP_PAUSE_NULL_OR_REVERSED`** | `ind`: `-0.0349 [-0.1747, +0.1285]`; `dive`: `+0.0365 [-0.0956, +0.1558]` | **`+0.1458 [+0.0868, +0.2224]`** |
| **R3 (`log_next_search` phases, `dive` FE)** | **`SEARCH_PHASES_MIXED`** | `ramp` **`-0.1335 [-0.2401, -0.0495]`**; `plat` **`+0.4927 [+0.2467, +0.8347]`**; `term` `-0.1185 [-0.3453, +0.0848]` | `ramp +0.1174`; `plat +0.0693`; `term -0.9624` |
| **R4 (`z_log_dur_k → z_log_dur_{k+1}`)** | **`TRUE_DIVE_FE_NULL`** | `ind`: `+0.0325 [-0.0283, +0.0910]`; `dive`: **`-0.0449 [-0.1023, +0.0069]`** (`LOIO [-0.0560, -0.0274]`) | `ind +0.1212 → dive -0.1423 [-0.2885, -0.0098]` |

### The mirror-image surprise: `term` hits *pause* in Dominica vs *search* in Norway

| Outcome (`S590Z`, `dive` FE, `3,442` pairs) | `log1p_ramp` | `log1p_plat` | `log1p_term` | `depth_m` | `log_mrate` | `log_xrate` |
| --- | --- | --- | --- | --- | --- | --- |
| **`log_pause`** (`post_buzz_pause_s`) | `+0.0365 [-0.0956, +0.1558]` | **`+0.6437`** `[+0.2838, +1.1743]` | **`-0.7521`** `[-1.0382, -0.3549]` | `+0.000465 [-0.0003, +0.0014]` | `-0.6794 [-1.7072, +0.2187]` | `-0.9240 [-2.0476, +0.1452]` |
| **`log_next_search`** (`post-pause`) | **`-0.1335`** `[-0.2401, -0.0495]` | **`+0.4927`** `[+0.2467, +0.8347]` | `-0.1185 [-0.3453, +0.0848]` | **`-0.001162`** `[-0.0016, -0.0008]` | **`-0.6832`** `[-1.3871, -0.1661]` | `+0.0814 [-0.4661, +0.6180]` |
| **`log_ttnb`** (`pause + search`) | **`-0.1261`** `[-0.2327, -0.0441]` | **`+0.4953`** `[+0.2486, +0.8429]` | `-0.1346 [-0.3570, +0.0653]` | **`-0.001103`** `[-0.0015, -0.0007]` | **`-0.6859`** `[-1.3858, -0.1602]` | `+0.0583 [-0.4975, +0.6019]` |

- **Two conserved cross-ocean laws stand out:**
  1. **`depth_m → log_next_search`** is nearly identical in both oceans: Dominica **`-0.001162 [-0.0016, -0.0008]`** (`LOIO [-0.0012, -0.0011]`) vs Norway **`-0.000861 [-0.0014, -0.0004]`**.
  2. **`terminal` compression shifts compartment:** In Norway `S101B` (`MAIN`), `log1p_term` compresses the **post-pause search interval** (`-0.9624`), whereas in Dominica `S590Z`, `log1p_term` compresses the **immediate post-buzz pause** (`-0.7521`, `LOIO [-0.8887, -0.6937]`) while `log_next_search` shows the same negative sign but smaller magnitude (`-0.1185`, CI spans `0`).
- **One clear non-replication:** `log1p_ramp` *extends* pause and `log_ttnb` in Norway (`+0.1458` / `+0.2592`), but is flat on pause (`+0.0365`) and **shortens** `log_next_search` / `log_ttnb` in Dominica (`-0.1335` / `-0.1261`).
- **True `dive` FE carryover (`R4`, `3,442` pairs / `243` dives):** Every single `3×3` sub-phase diagonal shifts negative between `ind` FE and true `dive` FE:
  - `ramp→ramp`: `+0.0192 [-0.0327, +0.0561]` → **`-0.0814 [-0.1283, -0.0342]`**
  - `plat→plat`: `+0.0479 [-0.0099, +0.0923]` → **`-0.0550 [-0.1028, -0.0136]`**
  - `term→term`: `+0.0764 [+0.0148, +0.1632]` → **`-0.0051 [-0.0636, +0.0742]`**
  - Under `S_UNWEIGHTED` (`ind +0.0607 [+0.0106, +0.1071] → dive -0.0207 [-0.0654, +0.0203]`) and `S_DIVE_EQ` (`ind +0.0873 [+0.0301, +0.1349] → dive -0.0107 [-0.0643, +0.0370]`), positive `ind`-FE autocorrelation vanishes under true `dive` FE — matching Norway's pseudo-dive FE collapse.

## Sensitivities (`dive` FE, `ind` 95% CI)

| Check (`n`) | `log_next_search` `ramp` / `plat` / `term` / `depth_m` | `log_pause` `ramp` / `plat` / `term` |
| --- | --- | --- |
| `S_NO_COMB` (`3,334`) | `-0.1444` / `+0.5259` / `-0.1183 [-0.3439, +0.0854]` / `-0.001137` | `+0.0472` / `+0.6808` / `-0.7793 [-1.0651, -0.3827]` |
| `S_CAP_600` (`3,435`) | `-0.1432` / `+0.4944` / `-0.1298 [-0.3482, +0.0668]` / `-0.001146` | `+0.0529` / `+0.6365` / `-0.7455 [-1.0370, -0.3405]` |
| `S_KIN_FULL` (`3,262`) | `-0.0968` / `+0.4875` / `-0.0870 [-0.3130, +0.1123]` / `-0.001090` | `+0.0824` / `+0.6028` / `-0.7275 [-1.0079, -0.3308]` |
| `S_NO_RATES` (`3,442`) | `-0.1078` / `+0.3053` / `-0.1463 [-0.3579, +0.0454]` / `-0.001101` | `+0.0408` / `+0.2283` / `-0.8876 [-1.1464, -0.5438]` |
| `S_UNWEIGHTED` (`3,442`) | `-0.1308` / `+0.5262` / `-0.1381 [-0.3227, +0.0705]` / `-0.001241` | `+0.0356` / `+0.7162` / `-0.7693 [-1.0375, -0.5603]` |
| `S_DIVE_EQ` (`3,442`) | `-0.1818` / `+0.5671` / `-0.1448 [-0.3436, +0.0662]` / `-0.001335` | `-0.0085` / `+0.7495` / `-0.7841 [-1.0381, -0.5425]` |

## Limitations & next decisive test

1. **Reused `S590Z` archive**; `D001..` deployment IDs never deanonymized; zero listener claim.
2. **Phase-definition difference:** `S590Z` defines `ramp`/`plateau`/`terminal` from individual click ICIs, whereas Norway `S101B` `ltab.csv` uses `0.5 s` binned click rates (`p90 × 0.70`), which can shift variance between `pause` and `next_search` if short pauses blur into the last `0.5 s` bin.
3. **Next decisive test:** Re-segment Norway **`S243C`** raw click-level buzz tables (`data_sheet_2.zip` + `data_sheet_3.zip`) at **click-by-click ICI resolution** (identical algorithm to `S590Z`!) to test whether Norway's `term → next_search (-0.9624)` vs Dominica's `term → pause (-0.7521)` split is a **true biological difference** (males foraging deep squid/fish vs females in Dominica) or a **`0.5 s` binning boundary artifact**!

## Verification

- Frozen plan commit: `2844e6ba42` (`experiments/s590z-search-interval-transfer/plan.md`).
- Unit tests: `test_score.py` → **`4/4 OK`** (`0.159s`).
- Independent zero-import verifier: `check.py` → **`CHECKED 10 quantities | MAX ABS DIFF: 6.099e-15`**.
