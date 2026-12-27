# Why `T-2513` Even-Lag Contrast Was `p = 0.001` in Azores While Binary Phase Sign Collapsed at Flat Amplitude in Norway

@sliday with Gemini · 2026-12-27 · Branch [`research/norway-azores-t2513-lag-decomposition`](https://github.com/sliday/whales2human/tree/research/norway-azores-t2513-lag-decomposition) (frozen plan `4fe6bba954`, pre-scoring note `dd0301047f`)

**Verdicts: `LAG_PARTIAL_OR_MARGINAL` (Axis A) · `PERIOD4_OR_NON_PERIOD2` (Axis B, `g4_pass = true`).** Re-analyzing Norway `S243C` (`51,474` windows, `28` tags, `23` days) and Azores `sw17_196a` (`1,608` `CLbz` / `2,658` `CLbz60` windows, `N = 1` whale, `26` dives) resolves the tension between [our flat-amplitude `S243C` audit](https://github.com/sliday/whales2human/tree/research/norway-t2513-nonlinear-amp-control) and [our Azores `T-2513` transfer check](https://github.com/sliday/whales2human/tree/research/azores-t2513-phase-transfer):

1. **The `±0.005` dead-zone did NOT hide phase continuity in `S243C` `FLAT_015`.** At `max(d_p, d_s) <= 0.15 dB` (`35,857`w / `22`d), **all three cross-half metrics turn negative** (`primary = -0.02378`, `cross_half_sign_nodz = -0.03931`, `cross_half_prod = -0.00226`, `p_sym_upper >= 0.998`). In `AMP > 0.50 dB` (`2,835`w, `5.5%` of `T-2513`), exact textbook period-2 alternation explodes (`primary = +0.22988`, `lag_contrast = +0.11983`, `r1..6 = [-0.236, +0.096, -0.221, +0.018, -0.206, +0.007]`).
2. **In `S243C`, `lag_contrast` drops by `47%` in `FLAT_015` (`+0.03408 → +0.01810`, `22/22`d, `p = 0.001`) and by `42–46%` under 5-fold run-CV `6×6` binned additive-ms amplitude control (`+0.01964` `ALL_28`, `+0.01837` `OTHER_24`, all days positive, `p = 0.001`).** In `OTHER_24` `FLAT_015` (`31,895`w / `18`d), `lag_contrast` sits right at `+0.02002` (`18/18`d), while in `ECHO_4` `FLAT_015` (`3,962`w / `4`d) it drops `73%` (`+0.03467 → +0.00950`).
3. **Azores `sw17_196a` shows strong positive zero-dead-zone phase continuity AND `lag_contrast`, but a *completely different* `r1..r6` shape.** `CLbz` yields `cross_half_sign_nodz = +0.10600 (p = 0.039)`, `cross_half_prod = +0.01894 (p = 0.002)`, and `lag_contrast = +0.04935 (p = 0.001, 22/26 dives +)` — yet **`r1..r6 = [+0.160, +0.127, -0.174, -0.165, -0.299, -0.243]`** (`r1` strongly **positive** and `r4` **negative**), rather than `S243C AMP > 0.50 dB`'s alternating `[-0.236, +0.096, -0.221, +0.018, -0.206, +0.007]`.

No listener claim is made. All encounters are reused (exploratory follow-up). No discovery row or progress-bar stage changes.

## Main Comparison Table

Exact `T-2513` windowing (`gaps in (0, 0.200] s`, `>= 73` marks, `>= 3.0 s`, `0.500 s` edge trim, non-overlapping `34`-mark / `33`-gap tiles, all gaps in `[0.012, 0.100] s`). `SEED = 20261224`. `cross_half_prod = (d1 * d2) / (4.0 * sqrt(v1 * v2)) in [-1, +1]` (pre-scoring note `dd0301047f`). `S243C` uses day/tag/run/window weighting with `10,000` field-year bootstraps; `sw17_196a` uses dive/run/window weighting with `2,000` dive bootstraps.

| Cohort / Stratum | Windows | Runs | Days/Dives | `primary` (dead-zone) | `sign_nodz` | `cross_half_prod` | `lag_contrast` (`95%` CI, `+`/`tot`) | `p_sym_upper` (`lag`) | `r1, r2, r3, r4, r5, r6` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- |
| `S243C ALL_28` raw | 51,474 | 3,968 | 23 d | `+0.03068` | `+0.02773` | `+0.01076` | `+0.03408` (`[+0.0291, +0.0381]`, `23/23`) | `0.001` | `-0.026, -0.012, -0.176, -0.123, -0.175, -0.110` |
| `S243C OTHER_24` raw | 45,621 | 3,476 | 19 d | `+0.03067` | `+0.02884` | `+0.01031` | `+0.03395` (`[+0.0264, +0.0382]`, `19/19`) | `0.001` | `-0.024, -0.013, -0.174, -0.122, -0.176, -0.113` |
| `S243C ECHO_4` raw | 5,853 | 492 | 4 d | `+0.03075` | `+0.02246` | `+0.01292` | `+0.03467` (`[+0.0331, +0.0393]`, `4/4`) | `0.001` | `-0.033, -0.008, -0.186, -0.128, -0.171, -0.098` |
| `S243C ALL_28` `cv6x6` | 51,474 | 3,968 | 23 d | `+0.02200` | `+0.01531` | `+0.00687` | `+0.01964` (`[+0.0171, +0.0220]`, `23/23`) | `0.001` | `-0.107, -0.004, -0.129, -0.113, -0.145, -0.105` |
| `S243C OTHER_24` `cv6x6` | 45,621 | 3,476 | 19 d | `+0.02541` | `+0.01733` | `+0.00656` | `+0.01837` (`[+0.0153, +0.0211]`, `19/19`) | `0.001` | `-0.114, -0.006, -0.125, -0.110, -0.141, -0.104` |
| `AZ CLbz` | 1,608 | 118 | 26 dv | `+0.03285` | `+0.10600` | `+0.01894` | `+0.04935` (`[+0.0307, +0.0707]`, `22/26`) | `0.001` | `+0.160, +0.127, -0.174, -0.165, -0.299, -0.243` |
| `AZ CLbz` `near_bottom` | 298 | 49 | 16 dv | `-0.03118` | `-0.06893` | `+0.03480` | `+0.07915` (`[+0.0257, +0.1592]`, `12/16`) | `0.001` | `+0.100, +0.151, -0.182, -0.104, -0.304, -0.208` |
| `AZ CLbz` `off_bottom` | 298 | 29 | 15 dv | `+0.05672` | `+0.14077` | `+0.01001` | `+0.04067` (`[+0.0219, +0.0599]`, `11/15`) | `0.001` | `+0.202, +0.122, -0.168, -0.183, -0.303, -0.261` |
| `AZ CLbz60` | 2,658 | 180 | 26 dv | `+0.05496` | `+0.09373` | `+0.02121` | `+0.05469` (`[+0.0353, +0.0769]`, `23/26`) | `0.001` | `+0.158, +0.139, -0.175, -0.160, -0.308, -0.236` |

## `S243C` Amplitude-Difference Dose–Response (`max(d_p, d_s)`)

Using exact `T-2513` `parity_level(level) = |mean(level[::2]) - mean(level[1::2])|` on the 34 marks of each window (yielding `35,857` windows at `<= 0.15 dB`; note that Iteration 53's narrower `24,896`w `FLAT_AMP_015` used a different endpoint-difference definition).

| Group | `m_amp` bin (dB) | Windows | Days | `primary` | `sign_nodz` | `cross_half_prod` | `lag_contrast` (`95%` CI, `LOYO`) | `r1, r2, r3, r4, r5, r6` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `ALL_28` | `<= 0.15` | 35,857 | 22 | `-0.02378` | `-0.03931` | `-0.00226` | `+0.01810` (`[+0.0131, +0.0217]`, `[+0.0166, +0.0195]`) | `+0.011, -0.030, -0.169, -0.151, -0.170, -0.129` |
| `ALL_28` | `0.15–0.25` | 7,740 | 22 | `+0.07609` | `+0.07692` | `+0.01748` | `+0.04940` (`[+0.0460, +0.0561]`, `[+0.0476, +0.0511]`) | `-0.048, +0.020, -0.182, -0.105, -0.194, -0.099` |
| `ALL_28` | `0.25–0.50` | 4,961 | 22 | `+0.18261` | `+0.20407` | `+0.04551` | `+0.08001` (`[+0.0709, +0.0852]`, `[+0.0782, +0.0821]`) | `-0.147, +0.061, -0.198, -0.049, -0.193, -0.047` |
| `ALL_28` | `> 0.50` | 2,835 | 22 | `+0.22988` | `+0.23511` | `+0.07757` | `+0.11983` (`[+0.0892, +0.1345]`, `[+0.1138, +0.1266]`) | `-0.236, +0.096, -0.221, +0.018, -0.206, +0.007` |
| `OTHER_24` | `<= 0.15` | 31,895 | 18 | `-0.01994` | `-0.03281` | `-0.00144` | `+0.02002` (`[+0.0157, +0.0227]`, `[+0.0188, +0.0208]`) | `+0.010, -0.027, -0.168, -0.148, -0.173, -0.129` |
| `OTHER_24` | `0.15–0.25` | 6,887 | 18 | `+0.07298` | `+0.07747` | `+0.01802` | `+0.05029` (`[+0.0462, +0.0591]`, `[+0.0481, +0.0532]`) | `-0.045, +0.018, -0.180, -0.104, -0.197, -0.098` |
| `OTHER_24` | `0.25–0.50` | 4,356 | 18 | `+0.18379` | `+0.19714` | `+0.04605` | `+0.08158` (`[+0.0703, +0.0874]`, `[+0.0796, +0.0843]`) | `-0.147, +0.060, -0.197, -0.045, -0.194, -0.048` |
| `OTHER_24` | `> 0.50` | 2,402 | 18 | `+0.21031` | `+0.22015` | `+0.06789` | `+0.10502` (`[+0.0561, +0.1233]`, `[+0.0904, +0.1116]`) | `-0.216, +0.076, -0.207, +0.000, -0.196, -0.011` |
| `ECHO_4` | `<= 0.15` | 3,962 | 4 | `-0.04107` | `-0.06856` | `-0.00595` | `+0.00950` (`[+0.0095, +0.0096]`, `[+0.0095, +0.0096]`) | `+0.016, -0.040, -0.174, -0.165, -0.155, -0.130` |

## Null-Adjusted Lag Shape (`Axis B`) & Extended `G4` Calibration

Subtracting the `G4` `unchanged` baseline (`r2..r6 = [+0.0314, +0.0069, -0.0152, -0.0635, -0.0827]`):
- **`S243C ALL_28` raw:** `[-0.0431, -0.1827, -0.1077, -0.1118, -0.0274]` (fails `(+, -, +, -, +)` at `r2`, `r4`, `r6`).
- **`AZ CLbz`:** `[+0.0961, -0.1807, -0.1494, -0.2358, -0.1599]` (fails `(+, -, +, -, +)` at `r4`, `r6`; raw `r1 = +0.160`).
- **CV diagnostic:** `pred_ms_sd = 0.567 ms` (`ALL_28`), `0.607 ms` (`OTHER_24`), `5/5` folds. Note that `r1` becomes more negative after CV (`-0.026 → -0.107` in `ALL_28`, `-0.024 → -0.114` in `OTHER_24`).

| `G4` plant (`2,000` valid each) | `primary` | `sign_nodz` | `cross_half_prod` | `lag_contrast` | `r2` | `r4` | Pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `unchanged` (jitter `±1 ms`) | `-0.0085` | `+0.0090` | `+0.0009` | `+0.0052` | `+0.0314` | `-0.0152` | yes |
| `delete` | `+0.0245` | `+0.0410` | `+0.0027` | `-0.0002` | `-0.0391` | `-0.0613` | yes |
| `add` | `-0.0180` | `-0.0160` | `-0.0005` | `-0.0024` | `-0.1078` | `-0.1043` | yes |
| `alternating` (`exp(±0.12)`) | `+1.0000` | `+1.0000` | `+0.9577` | `+0.9613` | `+0.9636` | `+0.9572` | yes |
| `local_reset` | `+0.0410` | `+0.0410` | `+0.0392` | `+0.9611` | `+0.9638` | `+0.9570` | yes |
| `period4` | `-0.0065` | `-0.0350` | `+0.0000` | `+0.2325` | `-0.9302` | `+0.9190` | yes |

Notice `period4` yields a large false-positive **`lag_contrast = +0.2325`** despite `primary = -0.0065` and `r2 = -0.9302` — confirming why `lag_contrast` alone cannot identify period-2 alternation.

## Interpretation, Limitations & Next Decisive Test

- **What this resolves:** `T-2513`'s `lag_contrast` combines **two distinct phenomena**: (a) a massive **amplitude-coupled period-2 alternation** (`S243C AMP > 0.50 dB`: `prim +0.230`, `lag +0.120`, textbook `-,+,−,+,−,+` lags), and (b) a **residual low-frequency/even-odd ripple** (`S243C FLAT_015`: `lag +0.018` with negative cross-half phase; `AZ CLbz`: `lag +0.049`, `nodz +0.106`, but `r1 = +0.160`, `r4 = -0.165`). In Azores, `near_bottom` (`lag +0.079`) also doubles `off_bottom` (`lag +0.041`), unlike `primary` (`-0.031` vs `+0.057`).
- **Caveats:** Conditioning on window-level `parity_level <= 0.15 dB` can induce mild negative cross-half selection bias if amplitude and timing covary across halves; `5`-fold CV `6×6` residualization avoids subset selection and still cuts `S243C` `lag_contrast` by `42–46%` while leaving `+0.018–+0.020` (`p = 0.001`) and `primary = +0.022–+0.025`. Azores remains `N = 1` whale with zero click amplitudes.
- **Next decisive test:** Waveform-level / quadratic-detrended spectral analysis (`PSD` at `f = 0.5` cycles/click vs low-frequency curvature `f < 0.25`) on multi-whale buzz tags with calibrated click amplitudes (`ppeak`/`sel90`) outside `S243C`.

## Reproduce & Credits

- [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks): Isojunno & Miller (2018), *Front. Ecol. Evol.* (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`).
- [`S-AZORES-ECHO`](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [`S744A`](../../SOURCES.md#s744a-azores-click-trains): Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.*, Dryad v1 (`doi:10.5061/dryad.tqjq2bvwg`), CC0 1.0 (`sw17_196a_buzz.mat` `d62e28bd…`). Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/norway-azores-t2513-lag-decomposition
python3 -I test_score.py
python3 -I score.py --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --buzz-mat path/to/sw17_196a_buzz.mat --out results.json
python3 -I check.py --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --buzz-mat path/to/sw17_196a_buzz.mat --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.883s`); independent `check.py` (zero imports from `score.py`, `np.linalg.lstsq`, dense `72`-col Gram matrix, scalar loops) **`MAX ABS DIFF: 4.129e-16`** across all `9` checked quantities.
