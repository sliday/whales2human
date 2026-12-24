# Pre-EVAL Amendment (`v2`): Whole-Segment Concurrency Gate

- **Track / PR:** `T-1425` (`#1425`)
- **Parent frozen commit:** `0d03d6334` ([dclde15-pace-coupling-plan.md](dclde15-pace-coupling-plan.md), [dclde15_pace_coupling.py](dclde15_pace_coupling.py))
- **Status:** Committed and pushed **before downloading or reading any `EVAL` audio file** (`CINMS-B`, `CINMS-C`, `DCPP-C`).

## What Happened on `DEV` (8 Southern California dates, 2009–2010)

Running the unmodified frozen `v1` scorer (`0d03d6334`) on `DEV` verified clean `.x.flac` downloading, full 64-char SHA-256 hashing, 200 kHz / 2250.0 s decoding via `ffmpeg` pipe, zero residual raw files (`peak disk = 489.6 MB`), and real click detection (`102–2,170` clean clicks on 7 of 8 dates; `28` clicks on `2009-11-08`).

However, **`0 of 8` DEV files passed the whole-segment concurrency gate `MIN_CONCURRENT_FRAC = 0.60`** (the fraction of *all* active 10-s bins across an entire ~20–37 min encounter segment containing `>= 2` clicks from both `A` and `B`):

| Date | Site | Clean clicks | `n_A` / `n_B` | `sep_log10` | `conc_frac` | `v1` status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| 2009-04-23 | SOCAL-E | 1,598 | 458 / 1,140 | 0.3516 | 0.4514 | `low_conc(0.45)` |
| 2009-11-06 | SOCAL-R | 150 | 42 / 108 | 0.3051 | 0.1667 | `low_conc(0.17)` |
| 2009-11-07 | SOCAL-R | 177 | 52 / 125 | 0.5229 | 0.4483 | `seg_short;low_conc(0.45)` |
| 2009-11-08 | SOCAL-R | 28 | — | — | — | `low_clicks(28)` |
| 2009-11-10 | SOCAL-R | 352 | 69 / 283 | 0.2811 | 0.2500 | `low_conc(0.25)` |
| 2010-04-13 | SOCAL-R | 102 | 8 / 94 | 0.5134 | — | `poor_sep(sep=0.51,nA=8,nB=94);seg_short` |
| 2010-04-17 | SOCAL-R | 522 | 33 / 489 | 0.4193 | 0.0833 | `low_conc(0.08)` |
| 2010-04-18 | SOCAL-R | 2,170 | 215 / 1,955 | 0.4697 | 0.2930 | `low_conc(0.29)` |

On a stationary bottom-moored HARP, long encounters routinely include solo-whale margins as animals enter or leave range, so demanding `>= 60%` concurrency across the entire 35-min span eliminates even click-rich multi-whale encounters (e.g., `2009-04-23`: 1,598 clicks, 45.1% concurrent bins; `2010-04-18`: 2,170 clicks, 29.0% concurrent bins).

## Single Minimal Change in `v2`

- Leave `dclde15_pace_coupling.py` (`0d03d6334`) **unmodified** in the repository.
- In `dclde15_pace_coupling_v2.py`, change **only** `MIN_CONCURRENT_FRAC` from `0.60` to `0.20` (still requiring `>= 20%` of active 10-s bins in the segment to have `>= 2` clicks from both `A` and `B`, while individual forecast rows continue to require simultaneous valid regular ICIs in both `A` and `B` across consecutive bins `[k-2, k-1, k]`).
- **All other rules remain byte-for-byte identical:** click band (`2–15 kHz`), HF species-purity guard (`+3.0 dB`), SNR (`6.0`), refractory (`15 ms`), Otsu `sep_log10 >= 0.25`, `n_A >= 25`, `n_B >= 25`, echo-lag veto (`z > 6.0` AND `frac >= 0.15`), ICI band (`[0.25, 2.00] s`), LODO ridge (`λ = 1.0`), 500 circular shifts (`>= 60 s`), matched future-cue placebo, dominant-date drop, and all 5 verdict gates.
- Report the **unmodified `v1` (`conc_frac >= 0.60`)** outcome alongside `v2` (`conc_frac >= 0.20`) and a `conc_frac >= 0.40` sensitivity on `EVAL`.

Note: `DEV` `seg_cache` only retained `r_a`/`r_b` for segments passing `v1` (`conc >= 0.60`), so `DEV` stays scored as `0/8` (`inconclusive`) under `v1` without re-downloading `DEV` files. All 14 `EVAL` files with `>= 60 s` overlap remain completely untouched until after this commit is pushed.
