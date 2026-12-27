# Quadratic-Detrended Nyquist (`f = 0.5`) Spectrum Across Norway (`S243C`) and Azores (`sw17_196a`)

@sliday with Gemini · 2026-12-27 · Branch [`research/norway-azores-t2513-nyquist-spectrum`](https://github.com/sliday/whales2human/tree/research/norway-azores-t2513-nyquist-spectrum) (frozen plan `e23e2d43b2`, pre-scoring note `a88116331b`)

**Verdicts: `NYQUIST_SPIKE_MARGINAL` (Axis A) · `AZ_NYQUIST_SPIKE_PRESENT` (Axis B, `null_spike = +0.13327`, `g4_pass = true`).** Removing **quadratic** (parabolic) slow ICI curvature from each 16-gap half of `log(gaps)` reveals a **bimodal** spectrum in both Northern Norway (`S243C`) and the Azores (`sw17_196a`): a slow modulation hump at `S_2` (`f = 0.125` cycles/click: `1.35` in `S243C`, `1.72` in `AZ CLbz`) **plus** a sharp **Nyquist (`f = 0.5` cycles/click) period-2 line** (`nyquist_spike = S_8 - S_7`) above the `G4` timestamp-jitter baseline (`+0.13327`).

1. **Quadratic detrending does NOT collapse either archive.** In both `S243C` and `sw17_196a`, `quad_lag_contrast` is slightly *higher* than `lin_lag_contrast` (`S243C ALL_28`: `+0.03408 → +0.03602`; `AZ CLbz`: `+0.04935 → +0.05253`; `AZ CLbz60`: `+0.05469 → +0.06040`), ruling out pure parabolic slow-curvature leakage.
2. **In `S243C`, the Nyquist spike is heavily amplitude-coupled.** `AMP > 0.50 dB` (`2,835`w / `22`d) surges to **`ex = +1.31464` (`S_8 = 2.71`, `p = 0.001`)**. At flat amplitude (`FLAT_015 ALL_28`, `35,857`w / `22`d), the Nyquist spike drops to **zero excess above the jitter null (`spk = +0.14632`, `ex = +0.01305 [-0.02636, +0.04420]`, `p = 0.148`, `11/22`d)**; `FLAT_015 OTHER_24` (`31,895`w / `18`d) gives `ex = +0.02640 [-0.00932, +0.06125]` (`p = 0.032`). Under 5-fold run-CV `6×6` binned additive-ms amplitude control (zero subset selection), `OTHER_24` Nyquist excess falls `56%` (`+0.20227 → +0.08913 [+0.02238, +0.15558]`, `p = 0.001`, `14/19`d; `ALL_28`: `+0.21291 → +0.10729`, `p = 0.001`, `20/23`d).
3. **In Azores `sw17_196a`, a genuine Nyquist line sits atop the `S_2 = 1.72` slow wave.** `CLbz` (`1,608`w / `26`d) gives **`spk = +0.45113`, `ex = +0.31786 [+0.10421, +0.55532]` (`p = 0.005`, `18/26` dives `+`, `S_8 = 1.43`)**; `CLbz60` (`2,658`w / `26`d) gives **`spk = +0.54206`, `ex = +0.40879 [+0.17552, +0.66860]` (`p = 0.001`, `20/26` dives `+`, `S_8 = 1.54`)**. `near_bottom` (`298`w) concentrates the spike (`ex = +0.82118`, `S_8 = 1.93`, `p = 0.056`) relative to `off_bottom` (`298`w, `ex = +0.17538`, `S_8 = 1.27`, `p = 0.065`).

No listener claim is made. All encounters are reused (exploratory follow-up). No discovery row or progress-bar stage changes.

## Spectral & Detrending Summary Table

Exact `T-2513` windowing (`gaps in (0, 0.200] s`, `>= 73` marks, `>= 3.0 s`, `0.500 s` edge trim, `34`-mark / `33`-gap tiles, all gaps in `[0.012, 0.100] s`, disjoint halves `0..15` and `17..32`). `SEED = 20261224`. `S_1..S_8` are df-normalized one-sided DFT power densities (`f_k = k/16`, `f_8 = 0.5` Nyquist; white noise `E[S_k] = 1.0`, interior max `7.5`, Nyquist max `15.0`). `nyquist_spike = S_8 - S_7`; `excess = nyquist_spike - null_spike` where `null_spike = +0.13327` (`G4` `unchanged` jitter baseline).

| Cohort / Stratum | Windows | Days/Dives | `linL` | `qL` | `qPr` | `qXp` | `spk` | `excess` (`95%` CI, `p_up`, `+`/`tot`) | `LOYO` / `LODO` | `S_1..S_8` (`f = 1/16 .. 8/16`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| `S243C ALL_28` raw | 51,474 | 23 d | `+0.03408` | `+0.03602` | `+0.03068` | `+0.01133` | `+0.34618` | `+0.21291` (`[+0.1682, +0.2497]`, `0.001`, `21/23`) | `[+0.1968, +0.2263]` | `0.39, 1.35, 1.12, 0.98, 0.93, 0.95, 1.07, 1.42` |
| `S243C OTHER_24` raw | 45,621 | 19 d | `+0.03395` | `+0.03596` | `+0.03067` | `+0.01097` | `+0.33554` | `+0.20227` (`[+0.1049, +0.2471]`, `0.001`, `17/19`) | `[+0.1847, +0.2224]` | `0.39, 1.34, 1.12, 0.99, 0.93, 0.95, 1.08, 1.41` |
| `S243C ECHO_4` raw | 5,853 | 4 d | `+0.03467` | `+0.03631` | `+0.03075` | `+0.01306` | `+0.39673` | `+0.26346` (`[+0.2528, +0.2954]`, `0.001`, `4/4`) | `[+0.2528, +0.2954]` | `0.38, 1.38, 1.13, 0.94, 0.91, 0.96, 1.07, 1.47` |
| `S243C FLAT_015 ALL_28` | 35,857 | 22 d | `+0.01810` | `+0.01993` | `-0.02378` | `-0.00253` | `+0.14632` | `+0.01305` (`[-0.0264, +0.0442]`, `0.148`, `11/22`) | `[+0.0004, +0.0229]` | `0.40, 1.43, 1.17, 0.99, 0.93, 0.94, 1.04, 1.19` |
| `S243C FLAT_015 OTHER_24` | 31,895 | 18 d | `+0.02002` | `+0.02199` | `-0.01994` | `-0.00158` | `+0.15967` | `+0.02640` (`[-0.0093, +0.0613]`, `0.032`, `10/18`) | `[+0.0130, +0.0362]` | `0.40, 1.42, 1.16, 0.99, 0.93, 0.94, 1.05, 1.21` |
| `S243C AMP > 0.50 ALL_28` | 2,835 | 22 d | `+0.11983` | `+0.12269` | `+0.22988` | `+0.08049` | `+1.44791` | `+1.31464` (`[+0.9754, +1.4711]`, `0.001`, `21/22`) | `[+1.2152, +1.3952]` | `0.29, 0.93, 0.88, 0.87, 0.91, 1.00, 1.26, 2.71` |
| `S243C ALL_28 cv6x6` | 51,474 | 23 d | `+0.01964` | `+0.02065` | `+0.02200` | `+0.00721` | `+0.24056` | `+0.10729` (`[+0.0739, +0.1590]`, `0.001`, `20/23`) | `[+0.0877, +0.1169]` | `0.34, 1.11, 0.99, 0.97, 1.01, 1.11, 1.23, 1.47` |
| `S243C OTHER_24 cv6x6` | 45,621 | 19 d | `+0.01837` | `+0.01928` | `+0.02541` | `+0.00693` | `+0.22240` | `+0.08913` (`[+0.0224, +0.1556]`, `0.001`, `14/19`) | `[+0.0622, +0.1029]` | `0.33, 1.09, 0.99, 0.97, 1.02, 1.12, 1.24, 1.46` |
| `AZ CLbz` | 1,608 | 26 dv | `+0.04935` | `+0.05253` | `+0.03285` | `+0.02018` | `+0.45113` | `+0.31786` (`[+0.1042, +0.5553]`, `0.005`, `18/26`) | `[+0.2512, +0.3535]` | `0.62, 1.72, 1.11, 0.83, 0.77, 0.76, 0.98, 1.43` |
| `AZ CLbz near_bottom` | 298 | 16 dv | `+0.07915` | `+0.08214` | `-0.03118` | `+0.03074` | `+0.95445` | `+0.82118` (`[+0.0495, +1.9624]`, `0.056`, `11/16`) | `[+0.3498, +0.9581]` | `0.55, 1.51, 1.06, 0.84, 0.79, 0.81, 0.97, 1.93` |
| `AZ CLbz off_bottom` | 298 | 15 dv | `+0.04067` | `+0.04788` | `+0.05672` | `+0.01411` | `+0.30865` | `+0.17538` (`[-0.0461, +0.4395]`, `0.065`, `9/15`) | `[+0.1048, +0.2141]` | `0.63, 1.78, 1.18, 0.81, 0.78, 0.71, 0.96, 1.27` |
| `AZ CLbz60` | 2,658 | 26 dv | `+0.05469` | `+0.06040` | `+0.05496` | `+0.02378` | `+0.54206` | `+0.40879` (`[+0.1755, +0.6686]`, `0.001`, `20/26`) | `[+0.3438, +0.4497]` | `0.60, 1.68, 1.09, 0.82, 0.77, 0.77, 1.00, 1.54` |

CV diagnostic: `pred_ms_sd = 0.567 ms` (`ALL_28`), `0.607 ms` (`OTHER_24`), `5/5` folds. Azores `bottom_dist` median `0.1186` (raw units unverified).

## Extended `G4` Calibration (`2,000` valid sequences each, `SEED = 20261224`)

| Plant | Valid | `quad_primary` | `quad_lag_contrast` | `S_1` | `S_4` | `S_7` | `S_8` | `nyquist_spike` | Pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `unchanged` (jitter `±1 ms`) | 2,000 | `-0.0265` | `+0.0045` | `0.09` | `1.01` | `1.68` | `1.82` | `+0.1333` | yes |
| `white_noise` | 2,000 | `+0.0030` | `+0.0029` | `0.26` | `1.10` | `1.12` | `1.17` | `+0.0468` | yes |
| `slow_curve` | 2,000 | `-0.1285` | `-0.0018` | `1.42` | `0.68` | `0.83` | `0.86` | `+0.0314` | yes |
| `alternating` (`exp(±0.12)`) | 2,000 | `+1.0000` | `+0.9658` | `0.06` | `0.03` | `0.06` | `14.43` | `+14.3774` | yes |
| `period4` | 2,000 | `+0.0195` | `+0.2334` | `0.12` | `6.95` | `0.11` | `0.11` | `+0.0022` | yes |

Pre-scoring note `a88116331b` (committed before any real-data run) fixed the `S_4` interior-bin bound at `>= 6.0` (theoretical max `15 / 2 = 7.5` for `2` df).

## Limitations & Next Decisive Test

- **Amplitude confounding in Azores remains unresolved:** `sw17_196a_buzz.mat` lacks per-click `ppeak`/`sel90` amplitude columns, so although a genuine Nyquist `f = 0.5` line exists (`ex = +0.318` in `CLbz`, `+0.409` in `CLbz60`, concentrated `near_bottom` at `+0.821`), it cannot yet be separated from amplitude-coupled trigger timing shifts or near-bottom multipath effects.
- **Single Azores whale (`N = 1`) and reused `S243C` tags:** All deployments are exploratory; zero between-whale generalization in the Azores.
- **Jitter baseline sensitivity:** `null_spike = +0.1333` comes from `±1 ms` uniform jitter in `G4` `unchanged`; smaller jitter lowers the expected `S_8 - S_7` slope (making `excess` conservative), whereas larger jitter relative to `ICI` would raise it slightly (bounded near `~+0.13`).
- **Next decisive test:** Multi-whale non-Norwegian buzz deployments (`>= 10` whales/dates) with **per-click timestamps and calibrated amplitudes** (or waveforms), testing `nyquist_spike_excess` both under `6×6` CV amplitude control and in `near_bottom` vs `off_bottom` strata.

## Reproduce & Credits

- [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks): Isojunno & Miller (2018), *Front. Ecol. Evol.* (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`).
- [`S-AZORES-ECHO`](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [`S744A`](../../SOURCES.md#s744a-azores-click-trains): Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.*, Dryad v1 (`doi:10.5061/dryad.tqjq2bvwg`), CC0 1.0 (`sw17_196a_buzz.mat` `d62e28bd…`). Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/norway-azores-t2513-nyquist-spectrum
python3 -I test_score.py
python3 -I score.py --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --buzz-mat path/to/sw17_196a_buzz.mat --out results.json
python3 -I check.py --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --buzz-mat path/to/sw17_196a_buzz.mat --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.118s`); independent `check.py` (zero imports from `score.py`, `np.linalg.lstsq`, explicit cosine/sine DFT sums, dense `72`-col Gram matrix, scalar loops) **`MAX ABS DIFF: 7.883e-15`** across all `8` checked quantities.
