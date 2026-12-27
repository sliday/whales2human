# Within-Whale `~500 m` Depth Step and Deep Amplitude-Decoupling Paradox in Norway `S243C` Nyquist (`f = 0.5`) Buzz Alternation

@sliday with Gemini · 2026-12-27 · Branch [`research/norway-nyquist-depth-paradox`](https://github.com/sliday/whales2human/tree/research/norway-nyquist-depth-paradox) (frozen plan `c991d07d88`)

**Frozen verdicts: `WITHIN_WHALE_STEP_CONFIRMED` · `PHASE_STRENGTHENS_OR_MIXED` · `PROPORTIONAL_SCALING`.** Building on [Iteration 59](https://github.com/sliday/whales2human/tree/research/nyquist-scale-and-depth-ici), [Iteration 52](https://github.com/sliday/whales2human/tree/research/norway-echo-doublet-tag-audit), [Iteration 50](https://github.com/sliday/whales2human/tree/research/norway-plateau-recharge-vs-doublets), and [`T-2513`](https://github.com/DenisSergeevitch/whales2human/pull/2513), this audit tests four competing explanations for the sharp `~500 m` drop in `S243C` Nyquist (`f = 0.5`) alternation (`+0.41–+0.44` above `500 m` vs `+0.125` below `800 m`) and the apparent `m_amp` rise at `>= 800 m` (`51,449` windows, `28` tags, `23` dates; `2` clipped windows skipped; all `51,449` rows have finite `head_var`):

1. **The `~500 m` step is genuinely *within-whale* and replicates across both tag eras (`2008–2009` and `2016–2017`) and `OTHER_24`.**
   - **Pair A (`< 450 m` vs `> 550 m`, `18` deployments):** `nyq_raw` falls **`+0.3892 → +0.2048` (`Δ = -0.1844 [-0.2916, -0.0732]`, `12/18` neg, `p_flip = 0.0064`)**, and amplitude-residualized `nyq_cv6x6` falls **`+0.2902 → +0.1609` (`Δ = -0.1293 [-0.2402, -0.0272]`, `13/18` neg, `p_flip = 0.0342`)**. Negative in `OTHER_24` (`-0.1534, p = 0.022, nd = 16`), `DS2_0809` (`-0.1562, p = 0.156, nd = 9`), and `DS3_1617` (`-0.2126, p = 0.031, nd = 9`).
   - **Pair B (`< 450 m` vs `>= 800 m`, `11` deployments):** `nyq_raw` drops **`+0.3685 → +0.0590` (`Δ = -0.3095 [-0.4707, -0.1145]`, `9/11` neg, `p_flip = 0.0145`)** — below the `+0.1333` `G4` jitter null — and `nyq_cv6x6` drops **`+0.3138 → +0.1141` (`Δ = -0.1997 [-0.3136, -0.0658]`, `9/11` neg, `p_flip = 0.0195`)**.
2. **Lagging echoes, clipping, and fixed-delay doublets are ruled out.**
   - Every depth bin retains **`STRONG_THEN_LONG` polarity** (`phi_ici_ppeak > 0`, `phi_ici_sel90 > 0`, `dp_start_lms > 0`, `dp_end_lms < 0`), the opposite sign from a lagging echo (`strong → SHORT → weak → LONG`).
   - Only `2` candidate windows across all `28` tags contained any `clipped != 0` click.
   - On high-Nyquist windows (`nyq_raw > 1.0`, `11,324`w / `22`d), `t_short_ms` scales **proportionally** with `t_long_ms`: **`beta_scale = +0.9147 [+0.8895, +0.9349]`** (`LT_500m +0.9101`, `GE_500m +0.9382`, `OTHER_24 +0.9291`), decisively excluding a fixed-ms reflection or detector deadtime (`beta_scale ≈ 0`).
3. **Why `verdict_paradox` is `PHASE_STRENGTHENS_OR_MIXED` (honest frozen rule) and how the `m_amp` paradox resolves.**
   - Under the frozen rule, `PHASE_FLIP_OR_DECOUPLING` required `Pair A` `phi_ici_ppeak` or `phi_ici_sel90` to hit `p_flip < 0.01`. In `ALL_28` Pair A, `phi_ici_ppeak` decreases from **`+0.0415 → +0.0312` (`Δ = -0.0103 [-0.0182, -0.0014]`, `12/18` neg, `p_flip = 0.0323`)**, missing `0.01` by `0.022`, while `phi_ici_sel90` is flat (`-0.0031, p = 0.6266`). Notably, the decoupling is sharp in **`DS3_1617`** (`9` deps: `phi_ici_ppeak Δ = -0.0179, p = 0.008`; `phi_ici_sel90 Δ = -0.0161, p = 0.020`) and absent in `DS2_0809` (`-0.0026`, `+0.0100`).
   - In expanded 7-predictor within-day OLS (`depth_km`, `log_ici`, `med_ppeak_10db`, `med_dur_10db`, `log_pitch_var`, `log_head_var`, `log_odba`), **`depth_km` is *negative* on `m_amp` (`-0.1842 [-0.461, -0.059]`)** while **`log_ici` is strongly *positive* (`+0.6724 [+0.385, +1.054]`)**. Longer ICIs at depth (`22.3 → 28.5 ms`) inflate raw `m_amp` (`0.207 → 0.273`), masking the negative direct effect of depth on both `m_amp` and `phi_ici_ppeak` (`depth_km = -0.0227 [-0.039, -0.010]`).
4. **Acoustic level, pulse duration, and heading variance do not absorb the depth step.** Adding `med_ppeak_10db`, `med_dur_10db`, and `log_head_var` actually strengthens `depth_km` on `nyq_raw` (`-0.3126 → -0.3336 [-0.573, -0.184]`) and `nyq_cv6x6` (`-0.1699 → -0.1996 [-0.358, -0.083]`).

No listener claim is made. All deployments are reused (exploratory follow-up). No discovery row or progress-bar stage changes.

## Within-Deployment Paired Depth Contrasts (`deep − shallow`)

### Pair A (`< 450 m` vs `> 550 m`, `18` qualifying deployments)

Qualifying tags: `sw05_199a`, `sw05_199b`, `sw05_199c`, `sw08_152a`, `sw09_142a`, `sw09_160a`, `sw10_147a`, `sw10_149a`, `sw10_150a`, `sw16_131a`, `sw16_135a`, `sw17_179a`, `sw17_180a`, `sw17_182a`, `sw17_186a`, `sw17_186b`, `sw17_188a`, `sw17_191a`.

| Metric | Shallow (`<450 m`) | Deep (`>550 m`) | Mean `Δ` (`95%` dep CI) | `neg / n` | `p_flip_2s` |
| --- | ---: | ---: | --- | ---: | ---: |
| `nyq_raw` | `+0.3892` | `+0.2048` | **`-0.1844`** (`[-0.2916, -0.0732]`) | 12/18 | `0.0064` |
| `nyq_cv6x6` | `+0.2902` | `+0.1609` | **`-0.1293`** (`[-0.2402, -0.0272]`) | 13/18 | `0.0342` |
| `m_amp` (dB) | `+0.1938` | `+0.2001` | `+0.0063` (`[-0.0424, +0.0557]`) | 11/18 | `0.8028` |
| `phi_ici_ppeak` | `+0.0415` | `+0.0312` | **`-0.0103`** (`[-0.0182, -0.0014]`) | 12/18 | `0.0323` |
| `phi_ici_sel90` | `+0.0406` | `+0.0376` | `-0.0031` (`[-0.0133, +0.0091]`) | 11/18 | `0.6266` |
| `phi_ici_dur` | `-0.0120` | `-0.0107` | `+0.0013` (`[-0.0052, +0.0077]`) | 6/18 | `0.7103` |
| `phi_ppeak_dur` | `-0.0518` | `-0.0500` | `+0.0017` (`[-0.0053, +0.0095]`) | 9/18 | `0.6605` |
| `dp_start_lms` (dB) | `+0.0525` | `+0.0601` | `+0.0077` (`[-0.0279, +0.0469]`) | 8/18 | `0.7072` |
| `dp_end_lms` (dB) | `-0.0435` | `-0.0493` | `-0.0058` (`[-0.0492, +0.0352]`) | 10/18 | `0.7976` |
| `ddur_start_lms` (dB) | `-0.0173` | `-0.0126` | `+0.0047` (`[-0.0033, +0.0133]`) | 9/18 | `0.2934` |
| `t_short_ms` | `23.33` | `25.84` | `+2.52` (`[+0.71, +4.64]`) | 5/18 | `0.0199` |
| `t_long_ms` | `23.72` | `26.25` | `+2.53` (`[+0.66, +4.73]`) | 4/18 | `0.0256` |
| `ratio_ls` | `1.0169` | `1.0146` | `-0.0023` (`[-0.0056, +0.0009]`) | 12/18 | `0.2006` |
| `s2_raw` | `+1.4619` | `+1.3082` | `-0.1538` (`[-0.2916, -0.0384]`) | 15/18 | `0.0172` |

### Pair A Subgroups (`OTHER_24`, `DS2_0809`, `DS3_1617`)

| Subgroup | `n_deps` | `nyq_raw` `Δ` (`p_flip`) | `nyq_cv6x6` `Δ` (`p_flip`) | `phi_ici_ppeak` `Δ` (`p_flip`) | `phi_ici_sel90` `Δ` (`p_flip`) |
| --- | ---: | --- | --- | --- | --- |
| `OTHER_24` | 16 | `-0.1534` (`0.022`) | `-0.1206` (`0.058`) | `-0.0091` (`0.082`) | `-0.0025` (`0.713`) |
| `DS2_0809` | 9 | `-0.1562` (`0.156`) | `-0.0805` (`0.395`) | `-0.0026` (`0.722`) | `+0.0100` (`0.310`) |
| `DS3_1617` | 9 | **`-0.2126`** (`0.031`) | **`-0.1781`** (`0.034`) | **`-0.0179`** (`0.008`) | **`-0.0161`** (`0.020`) |

### Pair B (`< 450 m` vs `>= 800 m`, `11` qualifying deployments)

Qualifying tags: `sw05_199a`, `sw05_199b`, `sw05_199c`, `sw09_160a`, `sw10_149a`, `sw16_131a`, `sw17_182a`, `sw17_186a`, `sw17_186b`, `sw17_188a`, `sw17_191a`.

| Metric | Shallow (`<450 m`) | Deep (`>=800 m`) | Mean `Δ` (`95%` dep CI) | `neg / n` | `p_flip_2s` |
| --- | ---: | ---: | --- | ---: | ---: |
| `nyq_raw` | `+0.3685` | **`+0.0590`** | **`-0.3095`** (`[-0.4707, -0.1145]`) | 9/11 | `0.0145` |
| `nyq_cv6x6` | `+0.3138` | `+0.1141` | **`-0.1997`** (`[-0.3136, -0.0658]`) | 9/11 | `0.0195` |
| `m_amp` (dB) | `+0.1703` | `+0.2319` | `+0.0616` (`[-0.0128, +0.1321]`) | 4/11 | `0.1373` |
| `phi_ici_ppeak` | `+0.0404` | `+0.0232` | **`-0.0172`** (`[-0.0296, -0.0028]`) | 9/11 | `0.0446` |
| `phi_ici_sel90` | `+0.0425` | `+0.0312` | `-0.0113` (`[-0.0240, +0.0033]`) | 8/11 | `0.1578` |
| `phi_ici_dur` | `-0.0083` | `-0.0025` | `+0.0058` (`[-0.0045, +0.0141]`) | 3/11 | `0.2904` |
| `dp_start_lms` (dB) | `+0.0473` | `+0.0762` | `+0.0289` (`[-0.0280, +0.0966]`) | 5/11 | `0.4189` |
| `dp_end_lms` (dB) | `-0.0402` | `-0.0600` | `-0.0198` (`[-0.0926, +0.0440]`) | 6/11 | `0.5957` |

## Depth-Bin & `buzztype` Profiles

| Group | `w / d` | `nyq_raw` | `nyq_cv6x6` | `m_amp` | `phi_ici_ppeak` | `phi_ici_sel90` | `t_short` / `t_long` (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `ALL_28 < 250 m` | 16,478 / 19 | `+0.4099` | `+0.2461` | `0.2067` | `+0.0487` | `+0.0536` | `22.59` / `23.04` |
| `ALL_28 250–500 m` | 23,684 / 19 | `+0.4384` | `+0.2874` | `0.2199` | `+0.0402` | `+0.0341` | `22.30` / `22.73` |
| `ALL_28 500–800 m` | 5,779 / 13 | `+0.1958` | `+0.1979` | `0.1757` | `+0.0335` | `+0.0377` | `24.00` / `24.31` |
| `ALL_28 >= 800 m` | 4,586 / 5 | `+0.1247` | `+0.1665` | `0.2727` | `+0.0275` | `+0.0333` | `28.48` / `29.11` |
| `OTHER_24 < 250 m` | 14,293 / 16 | `+0.3837` | `+0.2128` | `0.1677` | `+0.0493` | `+0.0525` | — |
| `OTHER_24 250–500 m` | 21,831 / 16 | `+0.4513` | `+0.2917` | `0.2208` | `+0.0397` | `+0.0340` | — |
| `OTHER_24 500–800 m` | 4,737 / 11 | `+0.1951` | `+0.2023` | `0.1841` | `+0.0308` | `+0.0363` | — |
| `OTHER_24 >= 800 m` | 3,903 / 4 | `+0.1298` | `+0.1598` | `0.2870` | `+0.0270` | `+0.0334` | — |
| `buzztype: shallow-sparse` | 16,508 / 22 | `+0.3534` | `+0.2372` | `0.2136` | `+0.0459` | — | `22.94` / `23.35` |
| `buzztype: mid-active` | 20,437 / 20 | `+0.4332` | `+0.3044` | `0.2336` | `+0.0407` | — | `22.54` / `22.99` |
| `buzztype: deep` | 5,550 / 10 | `+0.1660` | `+0.1642` | `0.1664` | `+0.0305` | — | `24.89` / `25.25` |
| `buzztype: deep-descent` | 1,196 / 7 | `+0.3047` | `+0.1897` | `0.2719` | `+0.0411` | — | `30.48` / `31.14` |

## High-Nyquist Short-vs-Long Scaling (`nyq_raw > 1.0`)

Within-day OLS slope `beta_scale = d(log t_short_ms) / d(log t_long_ms)`:

| Subset | `n` (w / d) | `beta_scale` (`95%` day CI) |
| --- | ---: | --- |
| `ALL_28_hi_nyq` | 11,324 / 22 | **`+0.9147`** (`[+0.8895, +0.9349]`) |
| `LT_500m_hi_nyq` | 9,277 / 22 | `+0.9101` (`[+0.8853, +0.9316]`) |
| `GE_500m_hi_nyq` | 1,968 / 13 | `+0.9382` (`[+0.9204, +0.9529]`) |
| `OTHER_24_hi_nyq` | 10,081 / 18 | `+0.9291` (`[+0.9071, +0.9452]`) |

Fixed `med_ici` bins (`ALL_28_hi_nyq`): `< 18 ms` (`1,723w/18d`: `ts=16.65`, `tl=17.23`, `ratio=1.0403`, `phi_p=+0.0755`, `dp_s=-0.2192`); `18–24 ms` (`5,318w/21d`: `20.65`, `21.24`, `1.0298`, `+0.1115`, `+0.1190`); `24–32 ms` (`3,307w/20d`: `26.54`, `27.79`, `1.0529`, `+0.1361`, `+0.1015`); `>= 32 ms` (`822w/14d`: `38.93`, `42.06`, `1.1141`, `+0.1024`, `-0.3124`). Notice `dp_start_lms` flips mildly negative at both extremes (`< 18 ms` and `>= 32 ms`) in high-Nyquist windows, warranting waveform inspection on future raw audio.

## Expanded 7-Predictor Within-Day OLS (`51,449`w / `23`d, `ALL_28`)

| Outcome | `depth_km` | `log_ici` | `med_ppeak_10db` | `med_dur_10db` | `log_pitch_var` | `log_head_var` | `log_odba` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `nyq_raw` | **`-0.3336`** (`[-0.573,-0.184]`) | **`+0.4131`** (`[+0.248,+0.595]`) | `-0.0399` (`[-0.154,+0.030]`) | `+0.0977` (`[-0.214,+0.428]`) | `+0.0231` (`[-0.007,+0.055]`) | `+0.0135` (`[-0.013,+0.043]`) | `-0.0052` (`[-0.076,+0.071]`) |
| `nyq_cv6x6` | **`-0.1996`** (`[-0.358,-0.083]`) | **`+0.2379`** (`[+0.040,+0.443]`) | `-0.0297` (`[-0.113,+0.023]`) | `+0.2114` (`[-0.073,+0.513]`) | `+0.0302` (`[+0.002,+0.061]`) | `+0.0050` (`[-0.017,+0.029]`) | `-0.0526` (`[-0.106,-0.004]`) |
| `m_amp` | **`-0.1842`** (`[-0.461,-0.059]`) | **`+0.6724`** (`[+0.385,+1.054]`) | `+0.0598` (`[-0.070,+0.175]`) | `+0.6346` (`[+0.006,+1.264]`) | `-0.0295` (`[-0.095,+0.015]`) | `+0.0135` (`[-0.002,+0.030]`) | `+0.0046` (`[-0.068,+0.055]`) |
| `phi_ici_ppeak` | **`-0.0227`** (`[-0.039,-0.010]`) | **`+0.0181`** (`[+0.005,+0.033]`) | `+0.0047` (`[-0.004,+0.011]`) | `+0.0167` (`[-0.014,+0.039]`) | `-0.0002` (`[-0.002,+0.001]`) | `+0.0010` (`[-0.000,+0.003]`) | `-0.0012` (`[-0.007,+0.006]`) |
| `phi_ici_sel90` | `-0.0171` (`[-0.035,+0.000]`) | `+0.0239` (`[+0.006,+0.045]`) | `+0.0076` (`[+0.000,+0.015]`) | `-0.0178` (`[-0.052,+0.009]`) | `-0.0009` (`[-0.003,+0.001]`) | `+0.0016` (`[+0.000,+0.003]`) | `+0.0003` (`[-0.006,+0.008]`) |
| `phi_ici_dur` | `-0.0021` (`[-0.016,+0.009]`) | `+0.0069` (`[-0.003,+0.018]`) | `+0.0073` (`[+0.002,+0.016]`) | `-0.0185` (`[-0.038,+0.006]`) | `-0.0009` (`[-0.003,+0.001]`) | `-0.0004` (`[-0.002,+0.001]`) | `+0.0008` (`[-0.005,+0.007]`) |
| `s2_raw` | `+0.0666` (`[-0.102,+0.185]`) | **`-0.4586`** (`[-0.676,-0.234]`) | **`+0.1152`** (`[+0.042,+0.198]`) | `+0.1843` (`[-0.073,+0.484]`) | `+0.0103` (`[-0.004,+0.024]`) | `-0.0044` (`[-0.017,+0.008]`) | **`+0.1122`** (`[+0.070,+0.147]`) |

`OTHER_24` OLS7 mirrors `ALL_28`: `nyq_raw` `depth_km = -0.2635 [-0.514, -0.103]`, `log_ici = +0.3478 [+0.180, +0.547]`; `nyq_cv6x6` `depth_km = -0.1585 [-0.341, -0.012]`, `log_ici = +0.1848 [-0.009, +0.401]`; `m_amp` `depth_km = -0.1803 [-0.539, -0.024]`, `log_ici = +0.6686 [+0.324, +1.096]`.

## Limitations & Next Decisive Test

- **Limits:** Reused exploratory `S101B × S243C` deployments; `S243C` lacks raw acoustic waveforms, so `STRONG_THEN_LONG` polarity cannot separate pneumatic air-sac recharge from detector trigger time-walk (though Iteration 50 established both coexist); `dp_start_lms` sign flips in the `< 18 ms` and `>= 32 ms` high-Nyquist bins are descriptive post-hoc observations; zero listener claim; no discovery or progress-bar change.
- **Next decisive test:** Independent raw-waveform DTAG buzz recordings with calibrated hydrophone timing, per-click `IPI` / source level, and `>= 25 Hz` within-buzz kinematics spanning `< 450 m` and `>= 800 m` dives on `>= 10` whales outside `S243C`, testing whether true acoustic emission alternation collapses below `~500 m` hydrostatic pressure (`~51 atm`).

## Reproduce & Credits

- [`S101B`](../../SOURCES.md#s101b-buzz-tables) (`Data_Sheet_1.ZIP` `2b11e1a8…`, `IsojunnoMiller_2018_btab.csv` only; zero `.Rd`) & [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks) (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): Isojunno & Miller (2018), *Front. Ecol. Evol.*, `doi:10.3389/fevo.2018.00200`. Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/norway-nyquist-depth-paradox
python3 -I test_score.py
python3 -I score.py --sheet1 path/to/Data_Sheet_1.ZIP --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --out results.json
python3 -I check.py --sheet1 path/to/Data_Sheet_1.ZIP --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.003s`); independent zero-import `check.py` (explicit cosine/sine DFT sums, dense `72`-col Gram matrix, `np.linalg.lstsq` OLS7) **`CHECKED 14 quantities | MAX ABS DIFF: 6.756e-14`**.
