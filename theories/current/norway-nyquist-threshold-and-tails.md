# Threshold-vs-Linear Depth Shape and Extreme-ICI Polarity Reversal in Norway `S243C` Nyquist (`f = 0.5`) Buzz Alternation

@sliday with Gemini · 2026-12-27 · Branch [`research/norway-nyquist-threshold-and-tails`](https://github.com/sliday/whales2human/tree/research/norway-nyquist-threshold-and-tails) (frozen plan `cfec11dc92`)

**Frozen verdicts: `LINEAR_DEPTH_GRADIENT` · `OUTLIER_OR_ECHO4_DRIVEN` (`< 18 ms`) · `OUTLIER_OR_ECHO4_DRIVEN` (`>= 32 ms`).** This follow-up resolves the two open questions left by [Iteration 60](https://github.com/sliday/whales2human/tree/research/norway-nyquist-depth-paradox) on the same `S101B × S243C` encounters (`51,449` windows, `28` tags, `23` dates, `6` years; `2` clipped windows skipped; note that `data_sheet_2.zip` spans `2005–2010` [`sw05, sw08, sw09, sw10`], clarifying Iteration 60's informal `DS2_0809` label):

1. **Out-of-sample LODO within-day MSE favors a continuous linear depth gradient over every single step threshold (`0.30–0.70 km`), especially after amplitude residualization.**
   - **`nyq_raw` (+ `log_ici`, `M0 MSE = 3.314087`):** `M1_LINEAR` (`ΔMSE = +0.006113`) beats every single `M2_STEP(c)` (`0.30..0.70 km`; best in `[0.40, 0.60]` is `0.60` at `+0.005434`, `step_vs_lin = -0.000679 [-0.00375, +0.00228]`). Adding both terms together (`M3_LIN_STEP_050`) raises LODO `ΔMSE` slightly to **`+0.006698`** (`depth_km = -0.2281 [-0.371, -0.077]`, `step_050 = -0.1137 [-0.200, -0.030]`), consistent with a continuous decline slightly steeper across `500–700 m`.
   - **`nyq_cv6x6` (+ `log_ici`, amplitude-residualized):** `M1_LINEAR` (`+0.001579`) beats both every `M2_STEP(c)` (`best 0.60: -0.000541`) **and** `M3_LIN_STEP_050` (`+0.001235`), where **`depth_km = -0.1755 [-0.309, -0.001]`** while **`step_050` vanishes (`-0.0092 [-0.119, +0.091]`)**.
   - **Depth-only `nyq_raw` (no `log_ici`):** `M1_LINEAR` (`+0.004033`) beats `0.60` (`-0.000193`); `M3` reaches `+0.004594`.
   - **Per-year Pair A (`< 450 m` vs `> 550 m`):** `4/6` years negative (`12/18` deployments negative) — `2005` (`+0.0476, 1/3 neg`), `2008` (`-0.3498, 1/1`), `2009` (`-0.4319, 2/2`), `2010` (`-0.1116, 2/3`), `2016` (`+0.0276, 0/2`), `2017` (`-0.2812, 6/7`).
2. **Iteration 60's negative `dp_start_lms` reversals at `< 18 ms` and `>= 32 ms` are completely driven by a handful of extreme `m_amp > 1.50 dB` windows led by `sw09_153a` and `sw16_136a` (`ECHO_4`).**
   - In **`< 18 ms`** (`1,723w` high-Nyquist): removing `ECHO_4` flips `mean` from `-0.2192` to **`+0.0531 [-0.056, +0.117]`** (`med = +0.0687`, `win5 = +0.0928`, `frac_echo_pol = 0.208`). Even inside `ALL_28`, **`95.1%` (`1,638w`, `m_amp <= 0.50 dB`)** have `mean = +0.0851` and `med = +0.0680`, while just **`19` windows (`1.1%`, `m_amp > 1.50 dB`)** plunge to **`-13.33 dB` (`med = -16.94 dB`)**.
   - In **`>= 32 ms`** (`822w` high-Nyquist): removing `ECHO_4` flips `mean` from `-0.3124` to **`+0.0837 [-0.182, +0.337]`** (`med = +0.1144`, `win5 = +0.2156`, `frac_echo_pol = 0.173`). Inside `ALL_28`, **`59` windows (`7.2%`, `m_amp > 1.50 dB`)** plunge to **`-6.51 dB` (`med = -7.11 dB`)**, while `77.7%` (`639w`, `<= 0.50 dB`) are **`+0.1284` (`med = +0.0825`)** and `0.50–1.50 dB` (`124w`) are **`+0.2865` (`med = +0.4960`)**.
   - In **both** tail bins, the top two contributors across `ALL_28` are **`sw09_153a`** (`-3.70 dB` at `< 18 ms`; `-2.80 dB` at `>= 32 ms`) and **`sw16_136a`** (`-1.10 dB`; `-1.84 dB`).

No listener claim is made. All deployments are reused (exploratory follow-up). No discovery row or progress-bar stage changes.

## Part 1 — `100 m` Depth Profile (`ALL_28`)

| Depth bin | `n` (w / d) | `nyq_raw` | `nyq_cv6x6` | `m_amp` (dB) | `phi_ici_ppeak` | `med_ici` (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `0–100 m` | 1,772 / 7 | `+0.3601` | `+0.2606` | `0.3904` | `+0.0322` | `23.7` |
| `100–200 m` | 11,647 / 18 | `+0.4143` | `+0.2253` | `0.1777` | `+0.0507` | `22.2` |
| `200–300 m` | 4,997 / 9 | `+0.5193` | `+0.4049` | `0.2001` | `+0.0473` | `22.1` |
| `300–400 m` | 12,700 / 19 | `+0.4389` | `+0.3256` | `0.2171` | `+0.0369` | `22.4` |
| `400–500 m` | 7,235 / 11 | `+0.4638` | `+0.2915` | `0.2069` | `+0.0443` | `22.9` |
| `500–600 m` | 1,992 / 6 | `+0.2835` | `+0.2016` | `0.1822` | `+0.0415` | `23.5` |
| `600–700 m` | 2,014 / 7 | `+0.2227` | `+0.2213` | `0.1436` | `+0.0347` | `23.1` |
| `700–800 m` | 866 / 4 | `+0.0998` | `+0.1217` | `0.1819` | `+0.0384` | `24.3` |
| `800–900 m` | 481 / 2 | `+0.3539` | `+0.6057` | `0.2165` | `+0.0356` | `29.1` |
| `900–1000 m` | 270 / 2 | `-0.0382` | `+0.2127` | `0.2145` | `+0.0302` | `31.9` |
| `>= 1000 m` | 3,490 / 4 | `+0.1068` | `+0.1349` | `0.2467` | `+0.0234` | `29.9` |

## LODO Within-Day Model Comparison (`nyq_raw + log_ici`, `23` days, `M0 MSE = 3.314087`)

| Model | `ΔMSE vs M0` | `ΔMSE vs M1_LINEAR` | Notes |
| --- | ---: | ---: | --- |
| `M1_LINEAR` (`depth_km`) | **`+0.006113`** | `0.000000` | Best single-term model |
| `M2_STEP(0.30)` | `+0.000331` | `-0.005781` | — |
| `M2_STEP(0.40)` | `+0.002040` | `-0.004072` | — |
| `M2_STEP(0.45)` | `+0.003886` | `-0.002226` | — |
| `M2_STEP(0.50)` | `+0.005200` | `-0.000913` | — |
| `M2_STEP(0.55)` | `+0.004594` | `-0.001519` | — |
| `M2_STEP(0.60)` | `+0.005434` | `-0.000679` | Best in `[0.40, 0.60]`, day CI `[-0.00375, +0.00228]` |
| `M2_STEP(0.70)` | `+0.005645` | `-0.000467` | — |
| `M3_LIN_STEP_050` | **`+0.006698`** | `+0.000585` | `depth_km = -0.2281 [-0.371,-0.077]`, `step_050 = -0.1137 [-0.200,-0.030]` |

## Part 2 — High-Nyquist Extreme-ICI `dp_start_lms` Decomposition (`nyq_raw > 1.0`)

| Group | ICI bin | `w / d` | Mean (`95%` day CI) | Median | Winsor `5–95%` | `frac_echo_pol` | `frac_dp_neg` |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| `ALL_28` | `< 18 ms` | 1,723 / 18 | `-0.2192` (`[-0.706, +0.096]`) | `+0.0712` | `+0.0876` | `0.217` | `0.267` |
| `ALL_28` | `18–24 ms` | 5,318 / 21 | `+0.1190` (`[+0.084, +0.154]`) | `+0.0878` | `+0.1234` | `0.192` | `0.229` |
| `ALL_28` | `24–32 ms` | 3,307 / 20 | `+0.1015` (`[-0.046, +0.225]`) | `+0.1211` | `+0.1940` | `0.171` | `0.196` |
| `ALL_28` | `>= 32 ms` | 822 / 14 | `-0.3124` (`[-0.848, +0.126]`) | `+0.0932` | `+0.1406` | `0.197` | `0.288` |
| `OTHER_24` | `< 18 ms` | 1,658 / 16 | **`+0.0531`** (`[-0.056, +0.117]`) | `+0.0687` | `+0.0928` | `0.208` | `0.257` |
| `OTHER_24` | `18–24 ms` | 4,692 / 17 | `+0.1261` (`[+0.092, +0.164]`) | `+0.0852` | `+0.1198` | `0.202` | `0.233` |
| `OTHER_24` | `24–32 ms` | 2,906 / 16 | `+0.2099` (`[+0.150, +0.280]`) | `+0.1266` | `+0.2007` | `0.172` | `0.192` |
| `OTHER_24` | `>= 32 ms` | 702 / 11 | **`+0.0837`** (`[-0.182, +0.337]`) | `+0.1144` | `+0.2156` | `0.173` | `0.262` |
| `ECHO_4` | `< 18 ms` | 65 / 2 | **`-2.3978`** (`[-3.699, -1.096]`) | `+0.0719` | `-2.2786` | `0.290` | `0.350` |
| `ECHO_4` | `18–24 ms` | 626 / 4 | `+0.0887` (`[+0.001, +0.194]`) | `+0.0956` | `+0.1403` | `0.145` | `0.212` |
| `ECHO_4` | `24–32 ms` | 401 / 4 | `-0.3320` (`[-0.741, +0.037]`) | `+0.1163` | `+0.1681` | `0.168` | `0.213` |
| `ECHO_4` | `>= 32 ms` | 120 / 3 | **`-1.7649`** (`[-2.799, -0.653]`) | `+0.0361` | `-1.5025` | `0.284` | `0.385` |

### `m_amp`-Band Stratification (`ALL_28`, high-Nyquist tail bins)

| ICI bin | `m_amp <= 0.50 dB` (`w`, mean, med) | `0.50–1.50 dB` (`w`, mean, med) | `m_amp > 1.50 dB` (`w`, mean, med) |
| --- | --- | --- | --- |
| `< 18 ms` | `1,638w`, **`+0.0851`**, `+0.0680` | `66w`, `+0.5384`, `+0.6346` | **`19w`**, **`-13.3276`**, **`-16.9395`** |
| `>= 32 ms` | `639w`, **`+0.1284`**, `+0.0825` | `124w`, `+0.2865`, `+0.4960` | **`59w`**, **`-6.5058`**, **`-7.1098`** |

## Limitations & Next Decisive Test

- **Limits:** Reused exploratory `S101B × S243C` data; `800–1000 m` bins contain only `2` days each; no raw waveforms to inspect the `19` and `59` extreme `m_amp > 1.50 dB` windows directly; zero listener claim; no discovery or progress-bar change.
- **Next decisive test:** Independent raw-waveform DTAG buzz deployments (`>= 10` whales outside `S243C`) spanning `100–1,000+ m` with calibrated hydrophone timing and `>= 25 Hz` within-buzz kinematics, testing the linear hydrostatic pressure slope (`depth_km`) directly on emitted click spacing and waveforms.

## Reproduce & Credits

- [`S101B`](../../SOURCES.md#s101b-buzz-tables) (`Data_Sheet_1.ZIP` `2b11e1a8…`, `IsojunnoMiller_2018_btab.csv` only; zero `.Rd`) & [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks) (`data_sheet_2.zip` `8570ec45…`, `2005–2010`; `data_sheet_3.zip` `dd62b9ca…`, `2016–2017`): Isojunno & Miller (2018), *Front. Ecol. Evol.*, `doi:10.3389/fevo.2018.00200`. Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/norway-nyquist-threshold-and-tails
python3 -I test_score.py
python3 -I score.py --sheet1 path/to/Data_Sheet_1.ZIP --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --out results.json
python3 -I check.py --sheet1 path/to/Data_Sheet_1.ZIP --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.160s`); independent zero-import `check.py` (direct `np.linalg.lstsq` LODO without Gram subtraction) **`CHECKED 8 quantities | MAX ABS DIFF: 1.332e-15`**.
