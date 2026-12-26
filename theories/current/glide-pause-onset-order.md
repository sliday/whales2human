# Does Fluke-Stroke Slowing Lead or Follow Transit Click Pauses?

**Date:** 2026-12-26 · **Owner:** `@sliday` with Gemini · **Branch:** `research/glide-pause-onset-order`
**Stage:** Stage 3 (within-whale acoustic-motor timing; **zero listener claim**)
**Frozen plan:** [`plan.md`](../../experiments/glide-pause-onset-order/plan.md) (commit `87ed3fe6b`, before any scoring)
**Verdict:** **`PAUSE_LEADS_STROKE`**

> **Plain-language summary.** When a tagged Dominica sperm whale stops regular hunting clicks for more than 5 seconds during a dive's climb or descent (`745` pauses, `23` tags, `13` dates), its fluke-stroking energy (`ODBA` and pitch-oscillation `dpitch_rms`) **does not slow down 1.2–5.0 seconds beforehand**. It stays at active clicking baseline (even rising slightly on ascent in unsmoothed pitch speed, `+5.4%`, `p = 0.0007`) and then **plunges ~40% immediately after the last click** (`[+1.2, +5.0] s`). At click resumption (`731` pauses), the exact mirror occurs: stroking stays deeply suppressed right up to the first resumed click and **jumps sharply back up** after clicking resumes. Zero-filter-leakage windows (`1.2 s > 1.0 s` filter half-width) guarantee no smoothing bleeds across `t = 0`. **This is a within-whale timing finding only — no listener, meaning, or progress-bar check is claimed.**

## Closest prior work and pivot

- **Closest work:** [T-2960](s429c-ascent-descent-pause-asymmetry.md) (`#2960`) documented higher transit click-pause fraction (`> 2.50 s`) on ascent than descent across 6 of 7 regions. Sibling branch [`research/transit-pause-buzz-decomp`](https://github.com/sliday/whales2human/tree/research/transit-pause-buzz-decomp) (`d0ea43e86`) showed **`98.9%`** of the Norwegian ascent pause excess (`38` tags, `286` dives) and **`96.8%`** of Azores `sw17_196a` (`20` dives) is pure silence, and sibling branch [`research/transit-silent-glides-imu`](https://github.com/sliday/whales2human/tree/research/transit-silent-glides-imu) (`46855c287`) showed transit pauses coincide with lower compass-free stroking (`delta_odba = −0.2339`, `delta_dpitch = −0.3066` on `S06`; `−0.4573` on Azores `sw17_196a`). Related background: [T-170](stroke-restart.md) tests paired Norwegian whales' 1-minute buzzes → stroke restart (different event, archive, and question).
- **Why we did not compare coda vs non-coda pauses on `S06`:** A blinded overlap check (`±1.0 s`) matched `20 / 23` `S06` tags to `S19A` (`Date` parsed `DD-MM-YYYY` → `swYY_DDDx`). Only **`6 / 962` (`0.6%`)** transit pauses (`> 2.50 s`) overlapped any `S19A` coda — too sparse for a powered coda-vs-non-coda contrast, while confirming `S06` transit pauses are `99.4%` coda-free.

## Primary result (`S06` × `S429C`, `23` tags, `13` dates, strictly compass-free)

All primary and mirror windows use `ma2` (`half_W = 1.0 s`: `W = 21` at `10 Hz`, `W = 51` at `25 Hz`) with a `1.2 s` clearance gap across `t = 0`, so **zero samples in any pre-event window depend on any IMU sample at or after `t = 0`**, and vice versa. `raw` (`dpitch_raw = |diff(pitch)| × fs`) uses zero moving-average smoothing.

### Pause onset (`t = t_k`, last click before `> 5.00 s` pause; `B = [−15, −6] s`, `P = [−5.0, −1.2] s`, `I = [+1.2, +5.0] s`)

| Condition | Events (`tags/dates`) | Signal | `pre_drop` (`[−5.0, −1.2]`) | `in_drop` (`[+1.2, +5.0]`) | `onset_step` (`I − P`) | `pre_frac` | `p_pre` | `p_in` | `p_step` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **PRIMARY (pooled)** | `745` (`23/13`) | `odba` | `+0.0206` (`[−0.0117, +0.0495]`) | **`−0.5105`** (`[−0.6149, −0.4001]`) | **`−0.5312`** (`[−0.6337, −0.4203]`) | `−0.040` | `0.2138` | `0.0001` | `0.0001` |
| **PRIMARY (pooled)** | `745` (`23/13`) | `dpitch` | `−0.0038` (`[−0.0297, +0.0214]`) | **`−0.5354`** (`[−0.6578, −0.4182]`) | **`−0.5316`** (`[−0.6415, −0.4216]`) | `0.007` | `0.7709` | `0.0001` | `0.0001` |
| **G4 raw (zero MA)** | `745` (`23/13`) | `dpitch_raw` | **`+0.0525`** (`[+0.0259, +0.0808]`) | **`−0.2953`** (`[−0.3814, −0.2012]`) | **`−0.3478`** (`[−0.4492, −0.2550]`) | `−0.178` | `0.0007` | `0.0001` | `0.0001` |
| **Date-clustered** | `745` (`13` dates) | `odba` / `dpitch` | `+0.0144` / `−0.0104` | `−0.5336` / `−0.5475` (`13/13`) | `−0.5479` / `−0.5371` (`13/13`) | — | `0.4746` / `0.5366` | `0.0002` / `0.0002` | `0.0002` / `0.0002` |
| **G1 Ascent** | `272` (`23/13`) | `odba` / `dpitch` / `raw` | **`+0.1188`** / `+0.0740` / **`+0.1487`** | `−0.4832` / `−0.5263` / `−0.2396` | `−0.6019` / `−0.6003` / `−0.3883` | — | `0.0009` / `0.0758` / `0.0008` | — | `0.0001` / `0.0001` / `0.0001` |
| **G1 Descent** | `473` (`23/13`) | `odba` / `dpitch` / `raw` | `−0.0248` / `−0.0369` / `+0.0133` | `−0.5499` / `−0.5485` / `−0.3551` | `−0.5251` / `−0.5116` / `−0.3684` | — | `0.2983` / `0.0770` / `0.4446` | — | `0.0001` / `0.0001` / `0.0001` |
| **G2 Coda-free** | `740` (`23/13`, `5` excl.) | `odba` / `dpitch` / `raw` | `+0.0228` / `−0.0016` / `+0.0555` | `−0.5176` / `−0.5450` / `−0.3009` | `−0.5403` / `−0.5434` / `−0.3564` | — | `0.1619` / `0.9022` / `0.0004` | — | `0.0001` / `0.0001` / `0.0001` |
| **G3 Long (`> 8.0 s`)** | `375` (`23/13`) | `odba` / `dpitch` / `raw` | `+0.0260` / `−0.0075` / `+0.0303` | `−0.2013` / `−0.2130` / `−0.0662` | `−0.2273` / `−0.2055` / `−0.0965` | — | `0.3290` / `0.7871` / `0.2730` | — | `0.0063` / `0.0166` / `0.1663` |

- **Tag consistency (`PRIMARY`):** **`22 / 23` tags** (`13 / 13` dates) show negative `in_drop` and `onset_step` on `odba`, `dpitch`, and `raw`. The lone positive tag is `sw15_091a` (`n = 20`: `odba in = +0.273`, `step = +0.201`; `dpitch in = +0.307`). Strongest negative tag: `sw15_100a` (`n = 17`: `odba step = −1.231`).
- **Ascent pre-onset surge:** On ascent (`G1`), stroking actually rises *above* baseline during `[−5.0, −1.2] s` (`odba +0.1188, p = 0.0009`; `raw +0.1487, p = 0.0008`), before plunging `−0.6019` across `t_k`.

### Click resumption mirror (`t = t_{k+1}`, first click after `> 5.00 s` pause; `PR = [−5.0, −1.2] s`, `PO = [+1.2, +5.0] s`, `RB = [+6, +15] s`)

| Condition | Events (`tags/dates`) | Signal | `pre_resume` (`[−5.0, −1.2]`) | `post_resume` (`[+1.2, +5.0]`) | `resume_step` (`PO − PR`) | `p_step` |
| --- | --- | --- | --- | --- | --- | --- |
| **MIRROR (pooled)** | `731` (`23/13`) | `odba` | **`−0.6800`** (`23/23` neg) | `−0.1216` (`23/23` neg) | **`+0.5584`** (`[+0.4569, +0.6590]`, `23/23` pos) | `0.0001` |
| **MIRROR (pooled)** | `731` (`23/13`) | `dpitch` | **`−0.7228`** (`23/23` neg) | `−0.1835` (`23/23` neg) | **`+0.5394`** (`[+0.4231, +0.6553]`, `23/23` pos) | `0.0001` |
| **G4 raw (zero MA)** | `731` (`23/13`) | `dpitch_raw` | **`−0.3954`** (`23/23` neg) | `−0.1092` (`20/23` neg) | **`+0.2861`** (`[+0.1968, +0.3863]`, `21/23` pos) | `0.0001` |
| **G1 Ascent / Descent** | `282` / `449` | `odba` | `−0.6233` / `−0.7409` | `−0.0987` / `−0.1441` | `+0.5246` / `+0.5968` | `0.0001` / `0.0001` |
| **G2 Coda-free** | `727` (`4` excl.) | `odba` / `dpitch` / `raw` | `−0.6818` / `−0.7246` / `−0.3959` | `−0.1216` / `−0.1833` / `−0.1092` | `+0.5602` / `+0.5413` / `+0.2867` | `0.0001` |
| **G3 Long (`> 8.0 s`)** | `364` (`23/13`) | `odba` / `dpitch` / `raw` | `−0.4711` / `−0.5317` / `−0.1993` | `−0.1313` / `−0.1986` / `−0.1205` | `+0.3399` / `+0.3331` / `+0.0788` | `0.0004` / `0.0007` / `0.3520` |

### Out-of-archive Azores `sw17_196a` (`G5`, `S744A` + `S-AZORES-ECHO`, single whale, no primary vote)

Dive-clustered means across non-buzz pauses `> 5.00 s` (`25 Hz` pitch, `W = 51`, `CLreg` in absolute tag seconds):

| Condition | Events (`dives`) | `dpitch` `pre` / `post` / `step` | `p` (`pre` / `step`) | `dpitch_raw` `pre` / `post` / `step` | `p` (`pre` / `step`) |
| --- | --- | --- | --- | --- | --- |
| **Onset pooled** | `99` (`23`) | `−0.1601` / `−0.5872` / **`−0.4271`** | `0.0008` / `0.0004` | `−0.0676` / `−0.3602` / **`−0.2926`** | `0.0938` / `0.0010` |
| **Onset asc / desc** | `36` (`17`) / `63` (`22`) | `−0.2585` / `−0.4852` / `−0.2267` · `−0.1006` / `−0.7583` / `−0.6576` | `0.0832` / `0.2258` · `0.0947` / `0.0003` | `−0.1025` / `−0.3183` / `−0.2158` · `−0.0105` / `−0.4248` / `−0.4143` | `0.1699` / `0.0595` · `0.8512` / `0.0010` |
| **Resume pooled** | `94` (`22`) | `−0.8134` / `−0.0879` / **`+0.7254`** | `0.0001` / `0.0001` | `−0.4332` / `−0.0285` / **`+0.4047`** | `0.0001` / `0.0002` |
| **Resume asc / desc** | `33` (`17`) / `61` (`22`) | `−0.9112` / `−0.4040` / `+0.5072` · `−0.7944` / `+0.0263` / `+0.8207` | `0.0001` / `0.0115` · `0.0001` / `0.0001` | `−0.3594` / `−0.2212` / `+0.1381` · `−0.4865` / `+0.0292` / `+0.5157` | `0.0086` / `0.3051` · `0.0001` / `0.0001` |

On this single Azores whale, **`onset_step` still carries 73% of the `dpitch` drop** (`−0.4271` of `−0.5872`) and **81% of `dpitch_raw`** (`−0.2926` of `−0.3602`), and `raw_pre` is non-significant (`p = 0.0938`), while smoothed `dpitch_pre` shows a modest earlier dip (`−0.1601, p = 0.0008`), especially on ascent (`−0.2585`).

## Descriptive `1 s` event-aligned profile (`S06`, equal-tag mean log ratio)

> **Note on Jensen's inequality:** Because a `1 s` bin is shorter than a single fluke-stroke cycle (`~2–3 s`), `E[ln(stat_1s / stat_9s)]` sits below `0` during active baseline (`odba ≈ −0.08`, `dpitch ≈ −0.23`, `raw ≈ −0.11`). Read these bins for **shape and timing** rather than absolute zero.

| Onset bin (s) | `odba` | `dpitch` | `raw` | Resume bin (s) | `odba` | `dpitch` | `raw` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `[−5, −4)` | `−0.0561` | `−0.1860` | `−0.0453` | `[−5, −4)` | `−0.5907` | `−0.7535` | `−0.3255` |
| `[−4, −3)` | `−0.0810` | `−0.2143` | `−0.0526` | `[−4, −3)` | `−0.7366` | `−0.8937` | `−0.4559` |
| `[−3, −2)` | `−0.0146` | `−0.1836` | `−0.0133` | `[−3, −2)` | `−0.8413` | `−1.0425` | `−0.5566` |
| `[−2, −1)` | **`+0.0000`** | **`−0.1250`** | **`+0.0099`** | `[−2, −1)` | **`−0.8795`** | **`−1.1161`** | **`−0.6379`** |
| `[−1, 0)` | `−0.1228` | `−0.2570` | `−0.1518` | `[−1, 0)` | `−0.7085` | `−0.9579` | `−0.5529` |
| **`[0, +1)`** | `−0.3040` | `−0.4362` | `−0.2212` | **`[0, +1)`** | `−0.4216` | `−0.6230` | `−0.3898` |
| `[+1, +2)` | `−0.4493` | `−0.5787` | `−0.2810` | `[+1, +2)` | `−0.2726` | `−0.4596` | `−0.3230` |
| `[+2, +3)` | `−0.5543` | `−0.6875` | `−0.3610` | `[+2, +3)` | `−0.1939` | `−0.3695` | `−0.2110` |
| `[+3, +4)` | **`−0.6419`** | `−0.7971` | **`−0.4376`** | `[+3, +4)` | `−0.1622` | `−0.3615` | `−0.1876` |
| `[+4, +5)` | `−0.6385` | **`−0.8243`** | `−0.4251` | `[+4, +5)` | `−0.1353` | `−0.3100` | `−0.0983` |

In unsmoothed **`raw`** (`|diff(pitch)| × fs`), the drop begins inside the final **`~1.0 s`** right at the last click (`+0.0099` in `[−2, −1)` → `−0.1518` in `[−1, 0)` → `−0.4376` by `[+3, +4)`). Thus **stroking and clicking turn off nearly together (clicking stopping at most `~1 s` into the slowdown, with zero slowdown 2–5 s earlier)**, and clicking resumes right as stroking climbs sharply out of the glide trough.

## Strongest limitations and next decisive test

1. **Sub-second onset cannot separate simultaneous motor command from `< 1 s` lead:** Because `raw` dips in `[−1, 0)` (the last second before `t_k`), this rules out multi-second anticipatory gliding (`2–5 s` before the pause), **not** a tightly coupled `0.2–1.0 s` central motor-respiratory command or common state that turns off both clicking and fluking together.
2. **Heterogeneity in long pauses (`G3 > 8.0 s`):** Three tags (`sw15_091a`, `sw14_119a`, `sw15_100b`) show positive `odba_post` on `> 8.0 s` pauses, making the early-pause drop smaller (`−0.2013` vs `−0.5105` for all `> 5.0 s`). Longer pauses may mix passive glides with active maneuvers or silent swimming bouts.
3. **Single-whale Azores difference & compass-free scope:** `sw17_196a` shows a modest pre-onset `dpitch` dip (`−0.1601`, `raw` NS) and lacks `Aw`/3D acceleration. `S06` compass channels are excluded due to known polarity errors (`106b/114b/119b`).
4. **Zero listener claim:** Stage 3 within-whale acoustic-motor timing only; says nothing about another whale hearing or responding.
5. **Next decisive test:** Align **sub-second (`0.1 s`) fluke-stroke phase** (peak upstroke/downstroke crossings) to `t_k` and `t_{k+1}` on `S06` and Norwegian/Azores high-rate IMU tags to separate `0.0 s` simultaneous shutdown from a `0.5–1.0 s` acoustic-vs-fluke lag, and test whether `5–8 s` vs `> 8 s` pauses differ in pitch angle or vertical speed.

## Verification and reproducibility

```sh
python3 -B -m unittest -v experiments/glide-pause-onset-order/test_score.py
python3 -IB experiments/glide-pause-onset-order/score.py \
  --clall /path/to/clall.txt --s06-dir /path/to/S06 \
  --s19a /path/to/dswp-2014-2016-retagged-maor-2025.csv \
  --sw17-dir /path/to/sw17_196a \
  --out experiments/glide-pause-onset-order/results.json
python3 -IB experiments/glide-pause-onset-order/check.py \
  --clall /path/to/clall.txt --s06-dir /path/to/S06 \
  --sw17-dir /path/to/sw17_196a \
  --results experiments/glide-pause-onset-order/results.json
```

- `test_score.py`: **`5 / 5 OK`** (including bit-identical zero-filter-leakage check after fixing `cumsum` cancellation to `np.convolve`).
- `check.py` (zero imports from `score.py`): exact event counts on `S06` (`745` onset, `731` resume) and `sw17_196a` (`99` onset), **`MAX ABS DIFF: 1.388e-15`** across all `24` verified quantities.
- Results file: [`results.json`](../../experiments/glide-pause-onset-order/results.json).

## Sources

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) — Marques et al. and original tag/annotation teams (`clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`).
- [S06](../../SOURCES.md#s06-depth-and-posture) — Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024), v2, CC BY 4.0 (`prh*.mat`, `Aw`/`pitch`/`p` only).
- [S19A](../../SOURCES.md#s19a-retagged-deployment) — Assayag, Gero, Paradise and Diamant / DSWP (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, coda-exclusion guard only).
- [S744A](../../SOURCES.md#s744a-azores-click-trains) & [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) — Tønnesen, Oliveira, Johnson and Madsen (2020), Dryad v1 / Zenodo 3981161, CC0 1.0 (`sw17_196a_data.mat` `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004`, `sw17_196a_dive.mat` `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`).
