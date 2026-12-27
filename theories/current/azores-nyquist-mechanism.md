# What Drives the Azores (`sw17_196a`) Nyquist (`f = 0.5`) Buzz Spike and Slow `S_2` Wave?

@sliday with Gemini · 2026-12-27 · Branch [`research/azores-nyquist-mechanism`](https://github.com/sliday/whales2human/tree/research/azores-nyquist-mechanism) (frozen plan `ad69978d85`)

**Frozen verdicts (`CLbz60` `nyquist_spike`, `2,658`w / `26` dives):** **`pitch_rate = SUPPORTED`**; `detector_extra`, `seabed_echo`, `ici_scaling`, and `within_buzz_phase` are **`NULL_OR_UNCLEAR`**. On the single tagged Azores whale (`sw17_196a`, `108/108` buzzes aligned with `25 Hz` `pitch_data` and `depth_data`), the quadratic-detrended **Nyquist (`f = 0.5`) period-2 spike** grows **sharply stronger during calm, low-pitch-rate, low-vertical-speed intervals** — and **not** during vigorous beam-scanning or terminal capture maneuvers:

- **`log(|d(pitch)/dt| + 1e-4)` (within-dive):** `CLbz60` **`beta = -0.3096` (`95%` CI `[-0.6760, -0.0865]`, `p = 0.001`, `LODO [-0.3462, -0.1935]`)**; `CLbz` **`beta = -0.2606` (`[-0.5858, -0.0194]`, `p = 0.025`, `LODO [-0.3252, -0.1590]`)**.
- **`|vertical_speed|` (within-dive, m/s):** `CLbz60` **`beta = -0.6191` (`[-1.3155, -0.1212]`, `p = 0.008`, `LODO [-0.7124, -0.4539]`)**; `CLbz` **`beta = -0.7248` (`[-1.4582, -0.3042]`, `p < 0.001`, `LODO [-0.8301, -0.5637]`)**.
- Meanwhile, the slow **`S_2` wave (`~1.7`)** is completely flat vs pitch rate (`CLbz60` `+0.0566, p = 0.484`; `CLbz` `+0.0436, p = 0.559`) and vertical speed (`+0.1437, p = 0.364`; `+0.1369, p = 0.335`), cleanly decoupling `f = 0.5` alternation from `S_2` modulation.
- **Cross-ocean `S243C OTHER_24` (`45,621`w / `19`d) points the same way (away from short-ICI terminal capture):** `nyquist_spike` is **stronger at *longer* `ICI`** (`log_ici` within-day `beta = +0.2550 [+0.0934, +0.4588]`, `p < 0.001`, `19/19` LODO `+`) and **stronger *early* in buzzes** (`u_phase` within-day `beta = -0.1470 [-0.2783, -0.0402]`, `p = 0.005`, `19/19` LODO `-`).

No listener claim is made. All deployments are reused (exploratory follow-up). No discovery row or progress-bar stage changes.

## Mechanism Results (`sw17_196a`, Azores, `N = 1` whale)

Overall parity with [Iteration 56](https://github.com/sliday/whales2human/tree/research/norway-azores-t2513-nyquist-spectrum): `CLbz` (`1,608`w / `118`r / `26`dv) `nyquist_spike = +0.45113` (`excess = +0.31786`), `S_2 = 1.7186`, `quad_lag = +0.05253`; `CLbz60` (`2,658`w / `180`r / `26`dv) `nyquist_spike = +0.54206` (`excess = +0.40879`), `S_2 = 1.6850`, `quad_lag = +0.06040`.

### Within-dive & between-buzz slopes

| Outcome | Predictor | List | `n` (w / dv) | `beta` (`95%` dive CI) | `p_boot_2s` | `LODO` range |
| --- | --- | --- | ---: | --- | ---: | --- |
| `nyquist_spike` | `log_pitch_rate` (within-dive) | `CLbz60` | 2,656 / 26 | **`-0.3096`** (`[-0.6760, -0.0865]`) | `0.001` | `[-0.3462, -0.1935]` |
| `nyquist_spike` | `log_pitch_rate` (within-dive) | `CLbz` | 1,606 / 26 | **`-0.2606`** (`[-0.5858, -0.0194]`) | `0.025` | `[-0.3252, -0.1590]` |
| `nyquist_spike` | `abs_vspeed` (within-dive, m/s) | `CLbz60` | 2,656 / 26 | **`-0.6191`** (`[-1.3155, -0.1212]`) | `0.008` | `[-0.7124, -0.4539]` |
| `nyquist_spike` | `abs_vspeed` (within-dive, m/s) | `CLbz` | 1,606 / 26 | **`-0.7248`** (`[-1.4582, -0.3042]`) | `<0.001` | `[-0.8301, -0.5637]` |
| `nyquist_spike` | `log_bdist` (between-buzz) | `CLbz60` | 997 / 22 | `-0.2372` (`[-0.8750, +0.2039]`) | `0.406` | `[-0.3253, +0.0133]` |
| `nyquist_spike` | `log_bdist` (between-buzz) | `CLbz` | 596 / 22 | `-0.2434` (`[-0.8608, +0.2091]`) | `0.373` | `[-0.3449, -0.0124]` |
| `nyquist_spike` | `log_ici` (within-dive) | `CLbz60` | 2,658 / 26 | `-0.2060` (`[-1.1425, +0.9067]`) | `0.648` | `[-0.6071, +0.0909]` |
| `nyquist_spike` | `log_ici` (within-dive) | `CLbz` | 1,608 / 26 | `-0.0716` (`[-0.9317, +0.9059]`) | `0.826` | `[-0.4286, +0.2120]` |
| `s2` | `log_pitch_rate` (within-dive) | `CLbz60` | 2,656 / 26 | `+0.0566` (`[-0.0982, +0.2067]`) | `0.484` | `[+0.0152, +0.0871]` |
| `s2` | `abs_vspeed` (within-dive, m/s) | `CLbz60` | 2,656 / 26 | `+0.1437` (`[-0.1508, +0.4822]`) | `0.364` | `[+0.0836, +0.2482]` |
| `s2` | `log_bdist` (between-buzz) | `CLbz60` | 997 / 22 | `+0.1549` (`[-0.0689, +0.3747]`) | `0.200` | `[+0.0623, +0.2004]` |
| `s2` | `log_ici` (within-dive) | `CLbz60` | 2,658 / 26 | `-0.3000` (`[-0.6834, +0.1396]`) | `0.160` | `[-0.4147, -0.2362]` |

### Group differences (`dive`-weighted, `2,000` dive bootstraps)

| Contrast | List | Group A | Group B | `Δ = A - B` (`95%` CI) | `p_boot_2s` | Verdict |
| --- | --- | --- | --- | --- | ---: | --- |
| `clbz60_has_extra - in_clbz_both` (`39.3%` extra) | `CLbz60` | `+0.7267` (`1,044w/14dv`) | `+0.4882` (`1,614w/26dv`) | `+0.2385` (`[-0.1661, +0.7381]`) | `0.255` | `NULL_OR_UNCLEAR` |
| `near_bottom - off_bottom` | `CLbz60` | `+0.9716` | `+0.4591` | `+0.5125` (`[-0.4040, +1.8108]`) | `0.378` | `NULL_OR_UNCLEAR` |
| `near_bottom - off_bottom` | `CLbz` | `+0.9545` | `+0.3086` | `+0.6458` (`[-0.2622, +1.8584]`) | `0.222` | — |
| `u_phase` `late - early` | `CLbz60` | `+0.4178` | `+0.2552` | `+0.1625` (`[-0.3252, +0.7414]`) | `0.550` | `NULL_OR_UNCLEAR` |
| `u_phase` `late - early` | `CLbz` | `+0.2592` | `+0.2111` | `+0.0481` (`[-0.3839, +0.5808]`) | `0.876` | — |

Note that `in_clbz_both` (`1,614`w / `26`dv, zero extra detections beyond `CLbz`) still retains **`+0.4882`** `nyquist_spike`, and `CLbz60` `u_phase` tertiles peak in the **middle** of buzzes (`low +0.2513`, `mid +0.6443`, `high +0.4323`; same in `CLbz`: `+0.2401`, `+0.5877`, `+0.3316`), matching steady mid-buzz hovering rather than onset or capture transients.

### Cross-ocean comparison (`S243C OTHER_24`, `45,621`w / `19`d)

Overall `nyquist_spike = +0.33554`, `S_2 = 1.3392`. Within-day slopes:
- `log_ici`: **`beta = +0.2550` (`[+0.0934, +0.4588]`, `p < 0.001`, `LODO [+0.2074, +0.3181]`)** — tertiles: `low +0.3109`, `mid +0.4284`, `high +0.3913` (edges `-3.943, -3.733`, i.e. `19.4, 23.9 ms`).
- `u_phase`: **`beta = -0.1470` (`[-0.2783, -0.0402]`, `p = 0.005`, `LODO [-0.1735, -0.0986]`)** — tertiles: `low +0.4039`, `mid +0.3186`, `high +0.3353` (edges `0.357, 0.625`).

## Interpretation, Limitations & Next Decisive Test

- **Consistent physical picture:** Calm, low-pitch-rate, low-vertical-speed gliding (`Azores`) and slower, earlier mid-buzz intervals (`Norway`) both elevate the `f = 0.5` Nyquist spike — ruling out vigorous head-scanning maneuvers or terminal shortest-ICI capture overlap as the primary driver. Steady geometry is equally consistent with (a) stable alternating emission/detection coupling and (b) a locked acoustic reflection path whose relative amplitude/trigger stays coherent across consecutive clicks.
- **Note on checksum typo fix:** One missing trailing hex digit (`6`) in `sw17_196a_dive.mat`'s pinned SHA-256 caused `score.py` to abort before reading any data; fixing the typo in `plan.md` and `score.py` did not alter any rule or threshold.
- **Limits:** `sw17_196a` is `N = 1` whale without click-level amplitudes; `bottom_dist` (`22` dives) and `extra_diff` (`14` dives) have wide CIs crossing zero, so modest seabed-echo or extra-click contributions are not ruled out.
- **Next decisive test:** Pair 3D pitch/heading kinematics with **per-click amplitudes (`ppeak`/`sel90`)** on `>= 10` multi-whale non-Norwegian buzz tags to test whether the calm-gliding Nyquist increase vanishes inside `FLAT_015` / after `6×6` CV amplitude control.

## Reproduce & Credits

- [`S-AZORES-ECHO`](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) / [`S744A`](../../SOURCES.md#s744a-azores-click-trains): Tønnesen, Oliveira, Johnson & Madsen (2020), *Biol. Lett.*, Dryad v1 (`doi:10.5061/dryad.tqjq2bvwg`), CC0 1.0 (`sw17_196a_buzz.mat` `d62e28bd…`, `sw17_196a_dive.mat` `64d3215e…`).
- [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks): Isojunno & Miller (2018), *Front. Ecol. Evol.* (`data_sheet_2.zip` `8570ec45…`, `data_sheet_3.zip` `dd62b9ca…`). Derived summaries only; zero raw rows redistributed.

```sh
cd experiments/azores-nyquist-mechanism
python3 -I test_score.py
python3 -I score.py --buzz-mat path/to/sw17_196a_buzz.mat --dive-mat path/to/sw17_196a_dive.mat --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --out results.json
python3 -I check.py --buzz-mat path/to/sw17_196a_buzz.mat --dive-mat path/to/sw17_196a_dive.mat --sheet2 path/to/data_sheet_2.zip --sheet3 path/to/data_sheet_3.zip --results results.json
```

Verified: `test_score.py` `4/4 OK` (`0.015s`); independent `check.py` (zero imports from `score.py`, `np.linalg.lstsq`, explicit cosine/sine DFT sums, scalar loops) **`MAX ABS DIFF: 9.021e-15`** across all `9` checked quantities.
