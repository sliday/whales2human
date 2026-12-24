# T-2463 · Depth-matched ascent vs. descent click pace across seven regions (S429C)

**Frozen primary verdict: `FAILED_NULL` (all-band `Δ = −0.0242`, 95% CI `[−0.0425, −0.0050]`, meeting the plan's `|Δ| < 0.03` and CI inside `[−0.05, +0.05]` null criterion). Exploratory lead: the strict transit-phase guard (`z <= 0.75 * z_max`, planned as a guard rather than a second route to success) gave `−0.1000` (`−9.51%`, `p = .0001`, 86/107 tags; post hoc speed-matched + transit `−0.1024`, `−9.73%`, 81/101 tags; post hoc same-day clusters `−0.1007`, 68/84 days).** Across 117 clean unexposed baseline tags (`848` dives, `5,320` within-dive 50-m depth bands) in seven regions, pooling all depths diluted the contrast because the bottom 25% layer (`z > 0.75 * z_max`, post hoc pooled) averages `+0.0067` (`+0.67%`, `p = .584`). In a post hoc regional transit split, all 7 regions had negative point estimates, though **GoM (`−0.0076`, `p = .799`, 10/20 tags)** and **Kaikoura (`−0.0259`, `p = .714`, 3/6 tags)** showed no clear effect while Dominica (`31/31`), Azores (`24/28`), Norway (`8/9`), and Delaware (`6/7`) drove the shift.

- **PR:** [#2463](https://github.com/DenisSergeevitch/whales2human/pull/2463) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Frozen plan:** [experiments/ascent-descent-click-pace/plan.md](../../experiments/ascent-descent-click-pace/plan.md)
- **Primary scorer:** [experiments/ascent-descent-click-pace/score.py](../../experiments/ascent-descent-click-pace/score.py)
- **Independent stdlib checker:** [experiments/ascent-descent-click-pace/check.py](../../experiments/ascent-descent-click-pace/check.py) (agrees to `2.776e-17 < 1e-9` across all 26 checks)
- **Stage / scope:** Stage 2/3 echolocation sonar kinematics on reused `S429C` baseline tags (no social call or listener claim). `README.md` discovery table and `assets/progress.json` unchanged.

## Primary (frozen), guard, and post hoc results

`Δ = median(ln ICI_asc) − median(ln ICI_desc)` matched within the **same dive and same 50-m depth band** (`0.20 <= ICI <= 2.50 s`, `|vz| > 0.30 m/s`, `>= 10` clicks each way; negative = faster clicking / shorter ICI on ascent). Two-sided tag sign-flip `p` and bootstrap 95% CI (10,000 resamples, seed `20261224`):

| Analysis / Guard | Status | Tags (Dives, Bands) | Mean `Δ` | % ICI shift | 95% CI | `p` (sign-flip) | Pos / Neg tags |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Primary (all bands)** | Frozen (`FAILED_NULL`) | 117 (848, 5,320) | **−0.0242** | **−2.39%** | **[−0.0425, −0.0050]** | .0129 | 38 / 79 |
| **Speed-matched (`abs(Δ_vz) <= 0.30 m/s`)** | Frozen guard | 117 (804, 2,528) | −0.0284 | −2.80% | [−0.0481, −0.0070] | .0070 | 36 / 81 |
| **Strict transit (`z <= 0.75 * z_max`)** | Frozen guard (exploratory lead) | 107 (565, 1,569) | **−0.1000** | **−9.51%** | [−0.1324, −0.0642] | **.0001** | 21 / 86 |
| **Same-day cluster (all bands)** | Frozen guard | 88 day-clusters | −0.0181 | −1.79% | [−0.0398, +0.0053] | .1259 | 32 / 56 |
| **Pooled bottom (`z > 0.75 * z_max`)** | Post hoc | 117 (846, 3,751) | +0.0067 | +0.67% | [−0.0160, +0.0317] | .5838 | 45 / 72 |
| **Speed-matched + Strict transit** | Post hoc | 101 (384, 685) | −0.1024 | −9.73% | [−0.1357, −0.0654] | .0001 | 20 / 81 |
| **Same-day cluster (strict transit)** | Post hoc | 84 day-clusters | −0.1007 | −9.58% | [−0.1364, −0.0594] | .0001 | 16 / 68 |

### Per-region breakdown (all bands frozen; transit vs. bottom post hoc — all committed in `score.py` and `check.py`)

| Region | All bands (frozen): `Δ` (`p`, neg/tags) | Strict transit `z <= 0.75 z_max` (post hoc): `Δ` (`p`, neg/tags) | Bottom `z > 0.75 z_max` (post hoc): `Δ` (`p`, neg/tags) |
| --- | --- | --- | --- |
| **Azores** | −0.0378 (.099, 20/29) | −0.1406 (−13.1%, `p = .0065`, 24/28) | −0.0077 (.679, 19/29) |
| **Delaware** | −0.0341 (.173, 6/7) | −0.1380 (−12.9%, `p = .0329`, 6/7) | +0.0066 (.952, 4/7) |
| **Dominica** | −0.0844 (.0001, 32/32) | −0.1310 (−12.3%, `p = .0001`, 31/31) | −0.0702 (.0001, 31/32) |
| **GoM** | +0.0309 (.045, 12/26) | −0.0076 (−0.8%, `p = .799`, 10/20 — no clear effect) | +0.0393 (.022, 12/26) |
| **Kaikoura** | +0.0483 (.319, 2/6) | −0.0259 (−2.6%, `p = .714`, 3/6 — no clear effect) | +0.1244 (.032, 0/6) |
| **Mediterranean** | −0.0638 (.195, 4/8) | −0.0824 (−7.9%, `p = .552`, 4/6) | −0.0533 (.252, 4/8) |
| **Norway** | +0.0690 (.141, 3/9) | −0.1037 (−9.8%, `p = .0210`, 8/9) | +0.2070 (.066, 2/9) |

## Interpretation and next step

1. **Frozen primary verdict (`FAILED_NULL`):** Pooling all depths below 150 m gave `Δ = −0.0242 [−0.0425, −0.0050]`, which satisfies the frozen `FAILED_NULL` rule (`|Δ| < 0.03` and 95% CI within `[−0.05, +0.05]`). Below `75%` of `z_max`, whales are inside the deep foraging layer where ascent vs. descent click pace averages `+0.67%` (`p = .584`) and turns positive in Norway, Kaikoura, and GoM.
2. **Exploratory transit-column lead (`−9.51%`, post hoc speed-matched `−9.73%`):** During upward vs. downward transit (`z <= 0.75 * z_max`), four regions (Dominica, Azores, Norway, Delaware) show ~10–13% shorter ICIs on ascent, while GoM (`−0.0076`, `p = .799`, 10/20) and Kaikoura (`−0.0259`, `p = .714`, 3/6) show no clear effect.
3. **Proposed out-of-sample replication:** Test the strict transit-column prediction (`Δ <= −0.05`, `z <= 0.75 * z_max`) on independent non-`S429C` tags with continuous pressure: `S744A` (Azores 2017, `sw17_196a`) and `S299R` (Norway **2016–2017**), **excluding `sw16_131a` and `sw16_134a`** (which are among the 118 `S429C` tags) and **cutting each tag strictly before its first sonar exposure** (since `BP` recurs between/after exposures).

## Verification

- `score.py --self-test` passed on synthetic symmetric (`delta ~ 0`) and +10% slower-ascent (`delta ~ +0.10`) dives.
- Independent pure-Python stdlib `check.py` verified both SHA-256 digests (`clall.txt`, `ListOfTagsUsed.txt`), all tag/dive/band counts, and equal-tag `mean_delta` across all 26 global, guard, pooled-bottom, and per-region (all-band, transit, bottom) checks to `max_abs_diff = 2.776e-17 < 1e-9`.
