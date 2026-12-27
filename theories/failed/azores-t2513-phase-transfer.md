# Azores transfer check of `T-2513` short–long buzz phase continuity (`sw17_196a`)

@sliday with Gemini · 2026-12-27 · Branch [`research/azores-t2513-phase-transfer`](https://github.com/sliday/whales2human/tree/research/azores-t2513-phase-transfer) (frozen plan `79ce867d5f`)

**Verdict: `NOT_REPLICATED_IN_AZORES` (`below_s243c_effect = false`, `g4_pass = true`).** On the independent Azores deployment `sw17_196a` ([S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [S744A](../../SOURCES.md#s744a-azores-click-trains), `N = 1` whale, `26` dives, `1,608` exact `T-2513` windows in `CLbz`), the dive-weighted disjoint-half sign score is **`+0.032854` (`95%` dive CI `[-0.025052, +0.086842]`, `p_flip_upper = 0.152`, `p_flip_2s = 0.326`, `16/26` dives positive, `LODO [+0.02450, +0.04917]`)**. That point estimate nearly matches Northern Norway `S243C` ([`T-2513`](../current/buzz-phase-continuity.md): `+0.030683`), so this **does not rule out** an effect of `S243C`'s size (`ci95_hi = +0.086842 >= +0.030`). It fails the frozen binary-sign replication bar because `ci95_lo <= 0` and `p_flip_upper > 0.05` on a single whale.

Two secondary signals remain notably positive on the same deployment:
1. The **continuous even-lag contrast** on `CLbz` is **`+0.049345` (`95%` CI `[+0.031851, +0.070991]`, `p_flip_upper = 0.001`, `22/26` dives positive, `LODO [+0.04206, +0.05192]`)**, exceeding `S243C` (`+0.034078`).
2. The broader **`CLbz60` sensitivity** (`2,658` windows, `26` dives) raises the sign score to **`+0.054959` (`[-0.002752, +0.119476]`, `p_flip_upper = 0.037`)** and the lag contrast to **`+0.054685` (`[+0.035889, +0.077034]`, `p_flip_upper = 0.001`, `23/26` dives positive)**.

No listener claim is made. No discovery entry or progress-bar stage changes.

## Why this test was run

In Northern Norway (`S243C`, `28` tags, `23` days, `51,474` windows), [`T-2513`](../current/buzz-phase-continuity.md) found `+0.030683` disjoint-half short–long phase agreement. A follow-up nonlinear amplitude/energy control ([`research/norway-t2513-nonlinear-amp-control`](https://github.com/sliday/whales2human/tree/research/norway-t2513-nonlinear-amp-control), `fac31110bf`) showed that `T-2513` vanishes (`+0.00006, p = 0.478`) in the `48.4%` (`24,896`w) of `S243C` windows with flat amplitude/energy parity (`<= 0.15 dB`). Testing exact `T-2513` rules on `sw17_196a` checks whether *detected* rapid-buzz phase continuity also appears in an independent ocean, tag, and analyst team (Tønnesen, Oliveira, Johnson & Madsen 2020), and whether seabed-echo clutter explains it.

The [plan](../../experiments/azores-t2513-phase-transfer/plan.md) was committed (`79ce867d5f`) before any phase score, lag contrast, or delay error was computed. Only blinded field availability and eligible window counts (`1,608` in `CLbz`, `2,658` in `CLbz60`) were inspected beforehand.

## Primary, sensitivity, and challenge results

All scoring uses exact `T-2513` window rules (`gaps in (0, 0.200] s`, `>= 73` marks and `>= 3.0 s`, `0.500 s` edge trim, non-overlapping `34`-mark / `33`-gap tiles, all gaps in `[0.012, 0.100] s`, disjoint halves `0..15` and `17..32`, linear detrend, dead-zone `0.005`), adapted to `N = 1` dive-clustered aggregation (equal windows → runs → dives). `SEED = 20261226`, `999` run-wise sign flips, `2,000` dive bootstraps.

| Measure (`sw17_196a`) | Windows | Runs | Dives | Dive-weighted | Pooled | `95%` dive CI | `p_flip_upper` (`p_flip_2s`) | Dives `+`/`-` | `LODO` range |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| `CLbz` primary sign | 1,608 | 118 | 26 | `+0.032854` | `+0.049129` | `[-0.025052, +0.086842]` | `0.152` (`0.326`) | `16`/`7` | `[+0.02450, +0.04917]` |
| `CLbz` even-lag contrast | 1,608 | 118 | 26 | `+0.049345` | `+0.043103` | `[+0.031851, +0.070991]` | `0.001` (`0.001`) | `22`/`4` | `[+0.04206, +0.05192]` |
| `CLbz` omission-clean | 1,600 | 118 | 26 | `+0.034144` | `+0.046875` | `[-0.025230, +0.088456]` | `0.145` (`0.313`) | `16`/`7` | `[+0.02551, +0.05051]` |
| `CLbz` strict `>= 10`-win dives | 1,581 | 112 | 22 | `+0.029106` | `+0.049968` | `[-0.018737, +0.078344]` | `0.151` (`0.293`) | `13`/`6` | `[+0.01898, +0.04431]` |
| `CLbz60` primary sign | 2,658 | 180 | 26 | `+0.054959` | `+0.063205` | `[-0.002752, +0.119476]` | `0.037` (`0.059`) | `16`/`7` | `[+0.03382, +0.06716]` |
| `CLbz60` even-lag contrast | 2,658 | 180 | 26 | `+0.054685` | `+0.046548` | `[+0.035889, +0.077034]` | `0.001` (`0.001`) | `23`/`3` | `[+0.04732, +0.05771]` |

Coverage & exclusions:
- `CLbz`: `108` buzzes, `66,782` marks; `26` run cuts, `15` short runs, `1,995` edge-trimmed marks, `1,926` incomplete-tail marks, `231` gap-gate rejections. Window sign counts (`-1`, `0`, `+1`): `129`, `1,271`, `208` (`1,600` after removing `8` omission-compatible windows: `129`, `1,267`, `204`).
- `CLbz60`: `108` buzzes, `140,917` marks; `27,161` run cuts, `27,088` short runs, `2,870` edge-trimmed marks, `2,936` incomplete-tail marks, `457` gap-gate rejections. Window sign counts (`-1`, `0`, `+1`): `200`, `2,090`, `368`.

### Fixed-delay echo vs proportional paired-period scaling

On phase-matched windows (`sign_h1 * sign_h2 == 1`) with paired-period ratio `>= 1.15`, **zero dives favor fixed-delay echoes** in either detection list:

| List | Windows | Runs | Dives | `err_fixed` | `err_prop` | `diff_fp = err_prop - err_fixed` | `95%` dive CI | Dives favoring fixed (`> 0`) / prop (`< 0`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `CLbz` | 48 | 35 | 18 | `0.264092` | `0.026538` | `-0.237554` | `[-0.272388, -0.201942]` | `0` / `18` |
| `CLbz60` | 84 | 68 | 21 | — | — | `-0.257811` | `[-0.303757, -0.215197]` | `0` / `21` |

This matches `S243C` (`diff_fp = -0.19247`, `18/18` days favoring proportional) and rules out a single constant-delay echo on the selected period-changing windows.

### Context median splits (`CLbz`)

| Split | Stratum | Windows | Runs | Dives | Dive-weighted | Pooled | `95%` dive CI | `p_flip_upper` | Dives `+`/`-` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |
| `bottom_dist` (`med = 0.1186`) | `near_bottom` | 298 | 49 | 16 | `-0.031177` | `+0.016779` | `[-0.204393, +0.126445]` | `0.627` | `8`/`5` |
| `bottom_dist` (`med = 0.1186`) | `off_bottom` | 298 | 29 | 15 | `+0.056717` | `+0.070470` | `[-0.002325, +0.117024]` | `0.042` | `7`/`3` |
| `depth` (`med = 551.62 m`) | `shallow` | 804 | 50 | 21 | `+0.036334` | `+0.050995` | `[-0.018827, +0.089701]` | `0.132` | `12`/`3` |
| `depth` (`med = 551.62 m`) | `deep` | 804 | 68 | 17 | `+0.016954` | `+0.047264` | `[-0.070943, +0.091132]` | `0.370` | `10`/`6` |
| `med_ici` (`med = 0.01867 s`) | `fast_ici` | 804 | 66 | 24 | `+0.022583` | `+0.048507` | `[-0.039520, +0.088704]` | `0.252` | `10`/`3` |
| `med_ici` (`med = 0.01867 s`) | `slow_ici` | 804 | 118 | 26 | `+0.038824` | `+0.049751` | `[-0.026607, +0.099167]` | `0.134` | `16`/`7` |
| `diurnal` | `day` | 505 | 65 | 12 | `+0.010481` | `+0.005941` | `[-0.078986, +0.093100]` | `0.408` | `6`/`5` |
| `diurnal` | `night` | 1,103 | 53 | 14 | `+0.052032` | `+0.068903` | `[-0.029464, +0.115614]` | `0.125` | `10`/`2` |

`bottom_dist` raw values span `0.0135–0.5436` across `77/108` finite buzzes (units not verified in the MATLAB schema; raw values used directly). The near-bottom vs off-bottom contrast goes **opposite** to a seabed-echo clutter prediction (`-0.0312` near-bottom vs `+0.0567` off-bottom).

### `G4` synthetic calibration (`2,000` valid sequences each, `SEED = 20261226`)

| Plant | Valid | Mean | Pass |
| --- | ---: | ---: | --- |
| `unchanged` | 2,000 | `-0.0190` | yes (`<= 0.10`) |
| `delete` | 2,000 | `-0.0175` | yes (`<= 0.10`) |
| `add` | 2,000 | `+0.0050` | yes (`<= 0.10`) |
| `alternating` (`exp(±0.12)`) | 2,000 | `+1.0000` | yes (`>= 0.85`) |

## Limitations & next decisive test

- **`N = 1` whale:** All `26` dives come from one tagged Azores animal on one deployment date. Dive-level inference cannot estimate between-whale variance or population prevalence, and has limited power for a `~+0.03` binary-sign effect when `79%` of windows (`1,271/1,608`) fall inside the `±0.005` dead-zone.
- **No click-level amplitudes:** `sw17_196a_buzz.mat` lacks per-click `ppeak`/`sel90` columns, so this test cannot apply the flat-amplitude control (`<= 0.15 dB`) that zeroed `T-2513` in `S243C`. Both the positive lag contrast (`+0.0493`) and `CLbz60` (`+0.0550`) remain compatible with either genuine rapid-buzz alternation or amplitude-coupled detector timing shifts.
- **Note on the `diurnal` crash fix before scoring:** The first run of `score.py` crashed on string labels (`'day'`/`'night'`) before printing any scores; parsing `diurnal` as strings did not change any numeric rule or frozen threshold.
- **Next decisive test:** Multi-whale non-Norwegian buzz deployments (`>= 10` whales/dates) that include **per-click timestamps and calibrated amplitudes** (or waveforms), so flat-amplitude (`<= 0.15 dB`) and continuous lag-contrast tests can be pre-registered together outside `S243C`.

## Reproduce & credit

Data: `sw17_196a_buzz.mat` (SHA-256 `d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2`), from Pernille Tønnesen, Cláudia Oliveira, Mark Johnson & Peter Teglberg Madsen (2020), [The long-range echo scene of the sperm whale biosonar](https://doi.org/10.1098/rsbl.2020.0134), Dryad v1 ([doi:10.5061/dryad.tqjq2bvwg](https://doi.org/10.5061/dryad.tqjq2bvwg)), CC0 1.0. Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/azores-t2513-phase-transfer
python3 -I -m unittest test_score.py
python3 -I score.py --buzz-mat path/to/sw17_196a_buzz.mat --out results.json
python3 -I check.py --buzz-mat path/to/sw17_196a_buzz.mat --results results.json
```

Verified:
- `test_score.py`: `4/4 OK` (`5.161s`).
- `check.py` (independent, zero imports from `score.py`, `np.linalg.lstsq`, scalar aggregation): matched all `8` key quantities (`clbz_nwin`, `clbz_ndives`, `clbz_score`, `clbz_lag`, `clbz_omit_score`, `clbz_diff_fp`, `clbz60_nwin`, `clbz60_score`) with **`MAX ABS DIFF: 2.567e-16`**.
