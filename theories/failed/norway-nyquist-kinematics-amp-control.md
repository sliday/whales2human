# Norway Test of Azores Calm-Gliding Nyquist (`f = 0.5`) Coupling (`S101B × S243C`)

@sliday with Gemini · 2026-12-27 · Branch [`research/norway-nyquist-kinematics-amp-control`](https://github.com/sliday/whales2human/tree/research/norway-nyquist-kinematics-amp-control) (frozen plan `29393751cd`)

**Frozen verdicts: `NOT_REPLICATED_IN_NORWAY` (Axis A) · `NOT_APPLICABLE_OR_MIXED` (Axis B).** Pairing `S101B` buzz-level kinematics (`IsojunnoMiller_2018_btab.csv`, zero R objects) with `S243C` click-level timing and amplitude/energy marks (**`51,449 / 51,474` = `99.95%` exact window match, `28` tags, `23` days**) does **not** replicate the negative calm-gliding Nyquist (`f = 0.5`) coupling seen on the single tagged Azores whale ([`research/azores-nyquist-mechanism`](https://github.com/sliday/whales2human/tree/research/azores-nyquist-mechanism): `log_pitch_rate beta = -0.3096, p = 0.001`; `abs_vspeed -0.6191, p = 0.008`):

- **`log_pitch_var` within-day slope turns weakly *positive* across `28` Norwegian whales:** `ALL_28` raw **`beta = +0.0361` (`95%` day CI `[+0.0016, +0.0691]`, `p = 0.041`, `LOYO [+0.0184, +0.0501]`)**; `cv6x6` **`+0.0293` (`[-0.0007, +0.0593]`)**; `FLAT_015` **`+0.0222` (`[+0.0062, +0.0379]`)**. `OTHER_24` matches (`+0.0372 [+0.0073, +0.0646]`, `cv6x6 +0.0303`).
- **`log_head_var` and `abs_vspeed` also lean *positive*:** `ALL_28` raw `log_head_var` **`+0.0340 [+0.0083, +0.0598]`** (`p = 0.005`), `abs_vspeed` **`+0.0458 [-0.0150, +0.1038]`** (`cv6x6 +0.0568 [+0.0062, +0.1104]`).
- **Unexpected dominant predictor — `depth_km` (shallow > deep):** `ALL_28` raw **`beta = -0.2801` (`[-0.4431, -0.1443]`, `p < 0.001`, `LOYO [-0.3275, -0.2208]`)**, attenuating **`45%`** under `6×6` CV (`-0.1527 [-0.2563, -0.0252]`) and **`68%`** in `FLAT_015` (`-0.0887 [-0.1757, +0.0514]`). In `OTHER_24`, **`deep` buzzes (`4,320`w / `8`d) show zero Nyquist excess above the `G4` jitter null (`+0.1240` vs `+0.1333`)**, whereas `mid-active` (`+0.4344`), `deep-descent` (`+0.3639`), and `shallow-sparse` (`+0.3397`) carry the entire signal.

No listener claim is made. All deployments are reused (exploratory follow-up). No discovery row or progress-bar stage changes.

## Within-Day Regression Slopes (`T-2513` hierarchy, `2,000` day bootstraps)

Overall means: `ALL_28` (`51,449`w / `23`d; `FLAT_015` `35,841`w / `22`d) `nyq_raw = +0.34660`, `nyq_cv6x6 = +0.24147`, `nyq_flat015 = +0.14681`, `m_amp = 0.2666 dB`, `s2_raw = 1.3459`; `OTHER_24` (`45,610`w / `19`d; `FLAT_015` `31,889`w / `18`d) `nyq_raw = +0.33579`, `nyq_cv6x6 = +0.22330`, `nyq_flat015 = +0.15996`, `m_amp = 0.2567 dB`, `s2_raw = 1.3392`. CV diagnostic: `pred_ms_sd = 0.567 ms` (`ALL_28`), `0.607 ms` (`OTHER_24`), `5/5` folds.

| Group | Covariate | `nyq_raw` (`95%` CI, `p`) | `nyq_cv6x6` (`95%` CI) | `nyq_flat015` (`95%` CI) | `m_amp` (`95%` CI) | `s2_raw` (`95%` CI) |
| --- | --- | --- | --- | --- | --- | --- |
| `ALL_28` | `log_pitch_var` | `+0.0361` (`[+0.0016, +0.0691]`, `0.041`) | `+0.0293` (`[-0.0007, +0.0593]`) | `+0.0222` (`[+0.0062, +0.0379]`) | `-0.0229` (`[-0.0823, +0.0183]`) | `+0.0283` (`[+0.0137, +0.0418]`) |
| `ALL_28` | `log_head_var` | `+0.0340` (`[+0.0083, +0.0598]`, `0.005`) | `+0.0191` (`[-0.0033, +0.0418]`) | `+0.0094` (`[-0.0034, +0.0198]`) | `+0.0039` (`[-0.0150, +0.0186]`) | `+0.0175` |
| `ALL_28` | `log_odba` | `+0.0450` (`[-0.0322, +0.1177]`, `0.243`) | `-0.0021` (`[-0.0605, +0.0532]`) | `+0.0282` (`[-0.0242, +0.0795]`) | `-0.0449` (`[-0.1406, +0.0233]`) | `+0.1523` |
| `ALL_28` | `abs_vspeed` | `+0.0458` (`[-0.0150, +0.1038]`, `0.153`) | `+0.0568` (`[+0.0062, +0.1104]`) | `+0.0291` (`[-0.0217, +0.0817]`) | `-0.0164` (`[-0.0624, +0.0206]`) | `-0.0533` (`[-0.0889, -0.0143]`) |
| `ALL_28` | `depth_km` | **`-0.2801`** (`[-0.4431, -0.1443]`, `<0.001`) | `-0.1527` (`[-0.2563, -0.0252]`) | `-0.0887` (`[-0.1757, +0.0514]`) | `-0.0809` (`[-0.3250, +0.0257]`) | `-0.0935` (`[-0.2671, +0.0354]`) |
| `OTHER_24` | `log_pitch_var` | `+0.0372` (`[+0.0073, +0.0646]`, `0.013`) | `+0.0303` (`[+0.0002, +0.0580]`) | `+0.0159` (`[-0.0024, +0.0344]`) | `-0.0295` (`[-0.0962, +0.0121]`) | `+0.0276` (`[+0.0138, +0.0415]`) |
| `OTHER_24` | `log_head_var` | `+0.0392` (`[+0.0115, +0.0665]`, `0.006`) | `+0.0208` (`[-0.0075, +0.0476]`) | `+0.0088` (`[-0.0072, +0.0208]`) | `+0.0023` (`[-0.0209, +0.0189]`) | `+0.0148` |
| `OTHER_24` | `log_odba` | `+0.0345` (`[-0.0339, +0.1034]`, `0.330`) | `-0.0038` (`[-0.0604, +0.0523]`) | `+0.0068` (`[-0.0487, +0.0598]`) | `-0.0468` (`[-0.1514, +0.0260]`) | `+0.1581` |
| `OTHER_24` | `abs_vspeed` | `+0.0610` (`[-0.0047, +0.1242]`, `0.069`) | `+0.0617` (`[+0.0047, +0.1170]`) | `+0.0385` (`[-0.0225, +0.1039]`) | `-0.0078` (`[-0.0620, +0.0306]`) | `-0.0399` |
| `OTHER_24` | `depth_km` | **`-0.2275`** (`[-0.3846, -0.0737]`, `0.012`) | `-0.1045` (`[-0.2119, +0.0677]`) | `-0.0633` (`[-0.1518, +0.1099]`) | `-0.0425` (`[-0.3283, +0.0765]`) | `-0.1265` |

## `buzztype` Breakdown (`nyquist_spike` vs `G4` jitter null `+0.1333`)

| `buzztype` | `ALL_28` (w / d) | `ALL_28` `nyq_raw` / `cv` / `m_amp` | `OTHER_24` (w / d) | `OTHER_24` `nyq_raw` / `cv` / `m_amp` |
| --- | ---: | --- | ---: | --- |
| `mid-active` | 20,437 / 20 | `+0.4332` / `+0.3044` / `0.2336` | 18,878 / 17 | `+0.4344` / `+0.2920` / `0.2226` |
| `shallow-sparse` | 16,508 / 22 | `+0.3534` / `+0.2372` / `0.2136` | 14,364 / 18 | `+0.3397` / `+0.2243` / `0.1840` |
| `deep-descent` | 1,196 / 7 | `+0.3047` / `+0.1897` / `0.2719` | 1,028 / 6 | `+0.3639` / `+0.2098` / `0.2834` |
| `deep` | 5,550 / 10 | `+0.1660` / `+0.1642` / `0.1664` | 4,320 / 8 | **`+0.1240`** / `+0.1362` / `0.1627` |

## Caveats & Next Decisive Test

- **Scale mismatch with Azores `sw17_196a`:** `S101B` provides **buzz-level** `pitch_var` and `vspeed_mean`, whereas Iteration 57 measured **window-level `25 Hz`** `|d(pitch)/dt|` inside each `34`-click window. The sign reversal across `28` Norwegian whales shows calm-gliding is **not** a general buzz-level property across populations, though sub-buzz pitch-rate pauses inside Norwegian buzzes are untested here.
- **Depth-coupled foraging state (`shallow-sparse` / `mid-active` vs `deep`):** The sharp `depth_km` gradient (`-0.2801` raw → `-0.1527` `cv6x6` → `-0.0887` `flat015`) points to shallower, active prey pursuits (and associated amplitude alternation) rather than deep benthic foraging (`deep` `OTHER_24` = `+0.1240`, below the `+0.1333` jitter null).
- **Next decisive test:** Pair **high-rate (`>= 25 Hz`) within-buzz pitch/roll/acceleration** directly with **per-click amplitudes (`ppeak`/`sel90`)** on `>= 10` multi-whale tags outside `S243C` to separate sub-buzz kinematics from `depth_km` and `buzztype`.

## Reproduce & Credits

- [`S101B`](../../SOURCES.md#s101b-buzz-tables) (`Data_Sheet_1.ZIP`, `2b11e1a8…`, **`IsojunnoMiller_2018_btab.csv` only; `.Rd` never loaded**) and [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks) (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`): Saana Isojunno & Patrick J. O. Miller (2018), *Front. Ecol. Evol.*, `doi:10.3389/fevo.2018.00200` (Mark Johnson, Peter Madsen, 3S crews). Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/norway-nyquist-kinematics-amp-control
python3 -I test_score.py
python3 -I score.py --sheet1 path/to/Data_Sheet_1.ZIP --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --out results.json
python3 -I check.py --sheet1 path/to/Data_Sheet_1.ZIP --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.030s`); independent `check.py` (zero imports from `score.py`, `np.linalg.lstsq`, explicit cosine/sine DFT sums, dense `72`-col Gram matrix, scalar loops) **`MAX ABS DIFF: 1.443e-15`** across all `9` checked quantities.
