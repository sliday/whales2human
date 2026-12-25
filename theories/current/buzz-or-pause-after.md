# Shorter series after an announced pause are not caused by buzzes; longer pauses predict longer next series across both pause classes

**On `S429C` bottom-of-dive pauses, separating buzz interruptions (`g < 0.2 s`) from pause-terminated series (`g > 2.5 s`) rules out early buzz entry as the main driver of the shorter series after announced pauses — and reveals a general pause-duration recovery slope across both pause types.**
- **Primary 1 (`delta_p_buzz`, within-tag `announced − abrupt`):** **`+0.0132`** (Bonferroni 98.33% block CI `−0.0220` to `+0.0465`, `15−/31+` of `75` tags, `12` blocks, `n = 3,675/1,188`) → **`undecided`** (`+1.32 pp` vs `+3 pp` gate; raw pooled `20.7%` vs `8.7%` is a between-tag Simpson's paradox).
- **Primary 2 (`next_len`, pause-terminated only, `run`-matched `±25%`):** **`−14.07%`** (98.33% CI **`−21.20%` to `−3.47%`**, `41−/22+` of `63` tags, `12` blocks, `969` pairs) → **`shorter pause-terminated series`**. Adding pause duration (`run + g_pause ±25%`) still leaves **`−9.69%`** (`−14.84%` to `−2.14%`, `34−/19+` of `53` tags, `11` blocks, `762` pairs). Even out-of-archive Azores `sw17_196a` flips negative (`−7.81%`, `−20.09%` to `+9.34%`, `107/11`, `20` dives) once buzzes are excluded.
- **Primary 3 (`slope_dur_ann`, within-tag `d log(next_run) / d log(g_pause)` among announced pauses):** **`+0.3104`** (98.33% CI **`+0.2037` to `+0.4471`**, `26−/85+` of `111` tags, `16` blocks, `4,446` pauses; `15/16` blocks positive) → **`longer pause resets next series`**. *Crucial rival check:* abrupt pauses show a similar positive slope (`+0.1911`, `+0.0048` to `+0.3763`, `48` tags; pause-end only `+0.1779` vs `+0.1410` for announced), so the duration slope is a **general pause-duration effect**, not unique to announced pauses.

2026-12-25 · @sliday with Gemini · Exploratory mechanism check on reused `S429C` tags; directional out-of-archive check on `sw17_196a` · Follow-up to [`research/dive-stage-next-length`](https://github.com/sliday/whales2human/tree/research/dive-stage-next-length), [`research/next-length-matched`](https://github.com/sliday/whales2human/tree/research/next-length-matched), and [T-1767](late-click.md) · [Frozen plan](../../experiments/buzz-or-pause-after/plan.md) (`5e3fdc2f2`) · [Replay](../../experiments/README.md#buzz-or-pause-after)

## Closest studies and scope

In [`research/dive-stage-next-length`](https://github.com/sliday/whales2human/tree/research/dive-stage-next-length) (`cf967c332`), announced and abrupt bottom pauses occurred at nearly equal depths and bottom stages (`z_e +1.26 m`, `bot_frac +0.0088`), yet announced pauses were slightly shorter (`g_pause −1.57 s`, `54−/22+` tags) and followed by `−13.76%` shorter next series (`−8.35%` after adding `g_pause`). This tests two competing mechanisms:
1. **Prey / buzz interruption:** announced pauses lead into a buzz (`g < 0.2 s` proxy) sooner.
2. **Incomplete reset / air-limited run:** shortening persists in **pause-terminated** series (`g > 2.5 s`, no buzzes), and longer pauses precede longer next series.

Because this reuses the same `S429C` tags (`26606776...`, `7,559,858` rows, `150` tags, `17` `tag[:4]` blocks; Marques et al. and original tagging teams), **it is exploratory, not independent confirmation.** Single-whale biosonar timing only; no caller/recipient assignment or listener claim. Note that `g < 0.2 s` in `clall.txt` is a short-gap proxy, not verified acoustic buzz labels.

## Counts and primary results (`S429C`)

Of `4,774` announced and `1,288` abrupt bottom-of-dive pauses (`10,425` duplicate `sss` dropped):
- Announced next-series endings: **`3,774` pause, `988` buzz (`g < 0.2 s`), `12` record_end**.
- Abrupt next-series endings: **`1,171` pause, `112` buzz (`g < 0.2 s`), `5` record_end**.

| Primary test (Bonferroni 98.33% block CIs) | Estimate | 98.33% CI | LODO range | Tags (`− / +`) | Blocks | Sample | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **P1 `delta_p_buzz`** (unmatched, within-tag) | **+0.0132** | −0.0220 to +0.0465 | +0.0065 to +0.0261 | 15− / 31+ (75) | 12 | 3,675 / 1,188 | **undecided** |
| **P2 `next_len` pause-end** (`run ±25%`) | **−14.07%** | **−21.20% to −3.47%** | −15.66% to −9.78% | **41− / 22+ (63)** | 12 | 969 pairs | **shorter pause-terminated series** |
| **P3 `slope_dur_ann`** (`d log(nr) / d log(g_pause)`) | **+0.3104** | **+0.2037 to +0.4471** | +0.2727 to +0.3238 | **26− / 85+ (111)** | 16 | 4,446 pauses | **longer pause resets next series** |

All `10,000` bootstrap draws were defined (`random.Random(1767)`). An independent plain-Python checker ([`check.py`](../../experiments/buzz-or-pause-after/check.py)) reproduced all three primary estimates, CI limits, tag counts, and pair counts identically.

## Diagnostics (no vote)

| Diagnostic (`S429C`) | Estimate | 98.33% CI | LODO range | Tags (`− / +`) | Blocks | Sample |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `delta_p_buzz` (`run`-matched `±25%`) | +0.0196 | −0.0281 to +0.0682 | +0.0094 to +0.0367 | 10− / 19+ (70) | 12 | 1,091 pairs |
| `next_len` buzz-end (`run ±25%`) | −22.47% | −31.91% to +14.42% | −31.91% to +14.42% | 2− / 2+ (4) | 2 | 30 pairs |
| **`next_len` pause-end (`run + g_pause ±25%`)** | **−9.69%** | **−14.84% to −2.14%** | −10.97% to −7.18% | **34− / 19+ (53)** | 11 | 762 pairs |
| `slope_dur_abr` (all endings) | +0.1911 | +0.0048 to +0.3763 | +0.1354 to +0.2333 | 15− / 33+ (48) | 10 | 973 pauses |
| `slope_dur_ann` (pause-end only) | +0.1410 | −0.0279 to +0.2771 | +0.1103 to +0.1846 | 27− / 60+ (87) | 13 | 3,494 pauses |
| `slope_dur_abr` (pause-end only) | +0.1779 | +0.0406 to +0.3280 | +0.1509 to +0.2059 | 13− / 31+ (44) | 10 | 902 pauses |
| `next_pause_dur` (`log(g[end])`, `ann − abr`) | +1.40% | −8.36% to +8.18% | −1.53% to +3.40% | 25− / 43+ (68) | 12 | 3,134 / 1,083 |
| `pause_chain_ann` (`P(next ann \| ann − abr)`) | −0.0408 | −0.1088 to +0.0356 | −0.0548 to −0.0069 | 37− / 29+ (67) | 12 | 2,979 / 1,013 |

Notice why the pooled duration bins look flatter than the within-tag slope (`+0.3104`): `[3,5) s` median `next_run = 76.0` (`n = 788`, `p_buzz = 0.202`), `[5,10) s` = `91.0` (`n = 2,861`, `0.190`), `[10,20) s` = `88.0` (`n = 865`, `0.270`), `[20,60) s` = `86.0` (`n = 80`, `0.214`), `[60,inf) s` = `111.0` (`n = 13`, `0.238`). And importantly, **`pause_chain_ann` is slightly negative (`−0.0408`)** — an announced pause does *not* chain into another announced pause, and **`next_pause_dur` is flat (`+1.40%`)**.

## Block breakdown (`P1` / `P2` / `P3`)

| Block | `P1 delta_p_buzz` (`tags`) | `P2 next_len pause-end` (`tags`) | `P3 slope_dur_ann` (`tags`) |
| --- | ---: | ---: | ---: |
| `pm10` | −0.0112 (7) | −15.14% (7) | +0.1193 (7) |
| `pm13` | — | — | +1.1076 (5) |
| `sw01` | +0.0458 (3) | −25.89% (3) | +0.1211 (4) |
| `sw02` | +0.0048 (8) | −8.20% (6) | +0.1886 (11) |
| `sw03` | −0.0812 (9) | −14.95% (6) | +0.2768 (10) |
| `sw05` | — | — | +0.6511 (1) |
| `sw09` | — | — | +0.2712 (2) |
| `sw10` | — | — | −0.4490 (1) |
| `sw14` | +0.0100 (5) | −14.18% (4) | +0.2814 (7) |
| `sw15` | +0.0114 (16) | −25.53% (16) | +0.2851 (16) |
| `sw16` | +0.0000 (3) | −26.34% (3) | +0.4950 (6) |
| `sw17` | +0.0571 (2) | +24.91% (1) | +0.2777 (7) |
| `sw18` | +0.1175 (3) | +1.32% (1) | +0.5781 (4) |
| `sw19` | +0.0624 (9) | −9.66% (6) | +0.3796 (18) |
| `sw20` | +0.0273 (4) | +11.81% (4) | +0.1279 (5) |
| `sw21` | +0.0423 (6) | +2.54% (6) | +0.1103 (7) |

## Out-of-archive directional check (`sw17_196a`, Azores 2017, 1 whale, no vote)

Announced endings: `107` pause, `12` buzz, `1` record_end. Abrupt endings: `11` pause, `3` buzz.
- `delta_p_buzz`: **`−0.1134`** (95% dive CI `−0.3056` to `+0.0870`, `119/14`, `21` dives).
- `next_len` (pause-end only): **`−7.81%`** (95% dive CI `−20.09%` to `+9.34%`, `107/11`, `20` dives) — negative, matching `S429C` once buzzes are excluded.
- `next_len` (buzz-end only): `−4.92%` (`−69.73%` to `+199.17%`, `12/3`, `10` dives).
- `slope_dur_ann` (`n = 119`): **`−0.0671`** (does not replicate `S429C`'s positive slope in this single whale).

## Limits and next decisive test

- **Still exploratory on reused `S429C` tags;** `g < 0.2 s` is a short-gap proxy, not verified buzz audio.
- **Unexplained residual:** Even after restricting to pure pause-terminated series **and** matching both `run_pre` and `g_pause` (`±25%`), announced pauses still precede **`−9.69%`** (`−14.84%` to `−2.14%`, `53` tags, `11` blocks, `762` pairs) shorter next series — and neither depth, bottom stage, buzz entry, nor pause duration removes it!
- **Not unique to announced pauses:** `slope_dur` is positive after **both** announced (`+0.3104`) and abrupt (`+0.1911`) pauses (`+0.1410` vs `+0.1779` pause-end only), and `sw17_196a` gives `−0.0671`.
- **Next decisive test:** multi-whale tagged sperm whales **outside `S429C`** with verified buzz labels and depth (to confirm whether pause-terminated `next_len` truly shrinks after announced pauses). Inside `S429C`, check whether `g[e-1]` lateness ratio itself predicts `next_len` continuously (dose-response) rather than only at the `1.05–1.40` cutoff, and check `pause_chain` / `next_len` against **posture/turning** on the 27 `S06` tags that carry IMU data.
- **No listener claim:** single-whale biosonar timing only.

## Credit

- `S429C`: Tiago A. Marques and collaborators with the original tagging teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)).
- `sw17_196a`: Pernille Tønnesen, Peter T. Madsen, and collaborators ([S744A](../../SOURCES.md#s744a-azores-click-trains), [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure)). No source rows redistributed.
