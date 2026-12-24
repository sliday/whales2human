# T-2471 · Sperm whale codas do not share a universal gradual interior deceleration ramp across oceans

**Verdict:** **Failed universal interior-deceleration prediction (`TERMINAL_ONLY_OR_MIXED`).** Following [T-1762](../current/rhythm-universals.md), removing the final gap `ICI_m` from even codas (`5 <= nClicks <= 40`, excluding all `*NOISE*` labels and with normalized `S01` dates) across five cohorts shows that **gradual interior deceleration is NOT universal**:
- **Average terminal step (`d_term = ln(ICI_m) − mean(ln ICI_1..m-1)`)** is positive on average across the three major ocean catalogues (`S02` Pacific `+0.1548`, `p = .0001`; `S782M` Mediterranean `+0.4126`, `p = .0001`; `S01` Caribbean `+0.1109`, `p = .0002`, though with a major per-type exception in `5R1`, `1,510` of `3,369` `S01` even codas, where `d_term = −0.219`).
- **Interior slope (`s_int`, strictly excluding `ICI_m`)** varies across cohorts and coda types: positive in `S782M` Mediterranean (`+0.1447`, `p = .0001`) and `S03` 2023 Galápagos (`+0.2180`, `p = .0017`), weak in `S02` Pacific (`+0.0378`, `p = .0419`, 4× smaller than `d_term`), not distinguishable from zero in `S01` Caribbean (`−0.0370`, 95% CI `[−0.0969, +0.0221]`, `p = .230` across 87 parsed dates; `f_pos = 42.6%`, `p = .0145`, above `.01`), and negative in `S19A` Dominica single wearers (`−0.1849`, `p = .0053`, 10/13 dates negative; all 389 `S19A` codas are also in `S01`, so these are **not** two independent confirmations). Post hoc per-type breakdown shows the Dominica negative slope is **exploratory and type-dependent**, driven largely by `5R1`.

- **PR:** [#2471](https://github.com/DenisSergeevitch/whales2human/pull/2471) · **Owner:** @kviz781 · **Date:** 2026-12-24
- **Parent track:** [T-1762](../current/rhythm-universals.md) (final gap longest across oceans)
- **Frozen plan:** [experiments/interior-coda-deceleration/plan.md](../../experiments/interior-coda-deceleration/plan.md)
- **Primary scorer:** [experiments/interior-coda-deceleration/score.py](../../experiments/interior-coda-deceleration/score.py)
- **Independent stdlib checker:** [experiments/interior-coda-deceleration/check.py](../../experiments/interior-coda-deceleration/check.py) (agrees to `1.110e-16 < 1e-9` across all 5 cohorts)
- **Stage / scope:** Stage 2 cross-ocean coda structure on reused catalogues (`S02`, `S03`, `S782M`, `S01`, `S19A`). No listener claim; `README.md` discovery table and `assets/progress.json` unchanged.

## Primary results on even codas (`5 <= nClicks <= 40`, parsed `S01` dates, `*NOISE*` excluded)

Equal-date means with 10,000-flip two-sided date sign-flip `p` and 10,000-resample date-cluster bootstrap 95% CI (seed `20261224`):

| Cohort | Even codas (Cells, Dates) | Interior slope `s_int` | `p` (`s_int`) | Pos / Neg dates | Terminal step `d_term` | `p` (`d_term`) | Interior `f_pos` (`p`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **S02 Pacific** | 9,740 (1,297, 210) | +0.0378 [+0.0028, +0.0745] | .0419 | 126 / 84 | **+0.1548** [+0.1211, +0.1916] | **.0001** | 56.5% (.0025) |
| **S03 Galápagos 2023** | 45 (23, 12) | **+0.2180** [+0.1273, +0.3085] | **.0017** | 11 / 1 | +0.0964 [+0.0013, +0.1832] | .0727 | 83.6% (.0023) |
| **S782M Mediterranean** | 406 (145, 57) | **+0.1447** [+0.0842, +0.2114] | **.0001** | 41 / 16 | **+0.4126** [+0.3357, +0.4985] | **.0001** | 58.0% (.0779) |
| **S01 Caribbean** | 3,369 (376, 87) | −0.0370 [−0.0969, +0.0221] | .2300 | 37 / 50 | **+0.1109** [+0.0609, +0.1625] | **.0002** | 42.6% (.0145) |
| **S19A Dominica wearers** *(subset of S01)* | 389 (49, 13) | **−0.1849** [−0.2811, −0.0868] | **.0053** | 3 / 10 | −0.0183 [−0.1254, +0.0818] | .7427 | **22.8%** (.0019) |

## Post hoc Dominica breakdown: overlap with `S01` and coda-type dependence

All 389 `S19A` codas are contained in `S01` (2014–2016 Dominica recordings), so `S01` and `S19A` are **not** two independent confirmations. Furthermore, the `SD(ln ICI) < 0.25` threshold admits `5R1` (median SD `0.176`), which accounts for **1,510 of 3,369 (44.8%)** `S01` even codas and 63% of `S19A` even codas and shortens across both interior gaps and the final gap. Any Dominica interior acceleration is therefore **exploratory and coda-type-dependent**:

| Post hoc Dominica slice (`score.py`) | Codas (Dates) | Equal-date `s_int` (`p`) | Equal-date `d_term` (`p`) |
| --- | --- | --- | --- |
| `S01` even, **without `5R1`** | 1,859 (77) | **+0.0293** (.441) | **+0.2450** (.0001) |
| `S19A` even, **without `5R1`** | 142 (11) | −0.1314 (.099) | +0.1275 (.015) |
| `S01` even, **type median `SD < 0.10`** | 1,092 (36) | −0.0880 (.0124) | +0.0628 (.0003) |
| `S01` even, **pre-2014 only** | 2,408 (73) | −0.0242 (.501) | +0.1177 (.0002) |

Per-type breakdown of `S01` even codas (`n >= 20`, coda means / equal-date means):

| `S01` even type | Codas (Dates) | Median `SD` | Coda-mean `s_int` (eq-date) | Coda-mean `d_term` (eq-date) |
| --- | --- | ---: | ---: | ---: |
| `5R1` | 1,510 (69) | 0.176 | **−0.237** (−0.219) | **−0.219** (−0.211) |
| `5R3` | 642 (12) | 0.032 | +0.017 (−0.033) | +0.038 (+0.007) |
| `5R2` | 287 (22) | 0.070 | +0.003 (+0.030) | +0.052 (+0.040) |
| `6i` | 188 (52) | 0.213 | −0.065 (−0.060) | +0.204 (+0.217) |
| `8i` | 178 (45) | 0.174 | +0.119 (+0.138) | +0.296 (+0.306) |
| `7i` | 150 (48) | 0.228 | +0.216 (+0.204) | +0.330 (+0.273) |
| `9i` | 137 (42) | 0.204 | +0.136 (+0.165) | +0.405 (+0.435) |
| `6R` | 67 (8) | 0.035 | −0.013 (−0.009) | +0.031 (+0.068) |
| `8R` | 60 (20) | 0.222 | −0.482 (−0.481) | +0.034 (+0.081) |
| `10i` | 54 (27) | 0.235 | +0.180 (+0.207) | +0.471 (+0.483) |
| `9R` | 43 (15) | 0.083 | −0.225 (−0.303) | +0.080 (+0.109) |
| `10R` | 30 (11) | 0.100 | −0.219 (−0.260) | +0.118 (+0.126) |
| `7R` | 23 (5) | 0.053 | −0.043 (−0.041) | +0.042 (+0.071) |

### Reference: All codas (`5 <= nClicks <= 40`, even + uneven)

Including uneven codas amplifies the ocean divergence: `s_int` is positive in `S02` (`+0.3370`, `p = .0001`), `S03` (`+0.8114`, `p = .0002`), and `S782M` (`+0.6317`, `p = .0001`), and negative in `S01` (`−0.1382`, `p = .0001`) and `S19A` (`−0.3426`, `p = .0009`).

## Verification and what to preserve

- `score.py --self-test` verified `s_int = +0.300` on a linear ramp and `s_int = 0.000, d_term = +0.300` on a sharp terminal step.
- Independent pure-Python stdlib `check.py` verified all five SHA-256 digests, all eligible coda/cell/date counts (with normalized `S01` dates and `*NOISE*` excluded), and equal-date mean `s_int` and `d_term` across all 5 cohorts to `max_abs_diff = 1.110e-16 < 1e-9`.
- **What to preserve:** On cohort averages of even codas, final-gap lengthening (`d_term > 0`) appears across `S02`, `S782M`, and `S01` — though **not** in every coda type (e.g., Dominica `5R1`, `1,510` of `3,369` `S01` even codas, has `d_term = −0.219`) — whereas a universal gradual interior deceleration ramp (`s_int > 0`) is not supported. Any interior shortening in Dominica (`S19A` overlaps `S01`) is exploratory and coda-type-dependent.
