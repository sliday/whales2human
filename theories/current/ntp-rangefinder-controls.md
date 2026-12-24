# T-295 - S01/S06 data-integrity confirmation, two-tag NTP rangefinder geometry, and physical sensitivity controls for Dominica choruses

**Status.** Exploratory measurement audit, confirmation of `S01`/`S06` clock and sampling-rate records, and sensitivity analysis (no discovery in [README.md](../../README.md) changed).

- **Accountable owner:** `@antonakulov`
- **Plan (original `da9c1db` preserved verbatim + dated post-outcome log):** [experiments/ntp-rangefinder-boyle-plan.md](../../experiments/ntp-rangefinder-boyle-plan.md)
- **Replay script:** [experiments/ntp_rangefinder_controls.py](../../experiments/ntp_rangefinder_controls.py)
- **Sources:** [S01](../../SOURCES.md#s01-dominica-dialogues), [S06](../../SOURCES.md#s06-depth-and-posture), and [S81A](../../SOURCES.md#s81a-april-annotations) (`Shane_Annotations.xlsx`, SHA-256 `88f7651e...`).
- **Related tracks and prior `main` records confirmed here:** Confirms the `sw133a` clock offset and `12.5 Hz` `S06` sampling-rate records already in `main` ([#79](https://github.com/DenisSergeevitch/whales2human/pull/79), [#94](https://github.com/DenisSergeevitch/whales2human/pull/94), [one-minute-departure.md](one-minute-departure.md), and the [May 12 clock check](../failed/recipient-pace.md#may-12-clock-check) from [#6](https://github.com/DenisSergeevitch/whales2human/pull/6); see also [T-244](../failed/vowel-move.md) and [experiments/README.md](../../experiments/README.md)). Directly relates to merged [T-297](pair-range.md) ([#297](https://github.com/DenisSergeevitch/whales2human/pull/297), two-way pair distance) and [T-747](pair-voice.md) ([#747](https://github.com/DenisSergeevitch/whales2human/pull/747), date-by-date IPI voice test of single-source vs two-voice credits on the same tag pairs). Complements [T-49](convergence.md), [T-132](../failed/pitch-delay.md), [#85](https://github.com/DenisSergeevitch/whales2human/pull/85) (cross-tag IPI aspect risk), and open shared-tempo analyses ([#269](https://github.com/DenisSergeevitch/whales2human/pull/269), [#277](https://github.com/DenisSergeevitch/whales2human/pull/277)).

## Summary of verified findings

### 1. Confirmation of `S01` / `S06` clock and sampling-rate records, plus `S81A` workbook audit

1. **Confirmation of the `sw133a` (`2016-05-12`) `+7,446.3355 s` offset in `S01` (`sperm-whale-dialogues.csv`):**
   - Confirming the `sw133a` clock offset already recorded in `main` ([#79](https://github.com/DenisSergeevitch/whales2human/pull/79), [#94](https://github.com/DenisSergeevitch/whales2human/pull/94), [one-minute-departure.md](one-minute-departure.md), and the [May 12 clock check](../failed/recipient-pace.md#may-12-clock-check) from [#6](https://github.com/DenisSergeevitch/whales2human/pull/6)), all **`52 / 52`** `sw133a` codas in `S01` match `Shane_Annotations.xlsx` ([S81A](../../SOURCES.md#s81a-april-annotations)) by exact click count and inter-click intervals (`< 1 ms`), with constant offset `min = +7,446.3355 s`, `max = +7,446.3355 s`.
   - In `S06` (`sw16_133aprh10.mat`, total duration `29,965.8 s`), the whale's final dive (`p > 20 m`) ends at **`23,709.3 s`**, after which the tag floats at the surface (post-`23,800 s` median depth **`-0.09 m`**). `S01` timestamps (`7,733.3-27,821.3 s`) place **`45 / 52`** `sw133a` codas after that final dive (up to **`+4,112.0 s`** past `23,709.3 s`), whereas `Shane_Annotations.xlsx` (`287.0-20,375.0 s`) sits entirely inside the active diving record and aligns cleanly to `sw133b`.
2. **Confirmation of the two `12.5 Hz` `S06` sensor files:**
   - Confirming the `12.5 Hz` `prh13` rates already recorded in `main` ([experiments/README.md](../../experiments/README.md), [May 12 clock check](../failed/recipient-pace.md#may-12-clock-check) from [#6](https://github.com/DenisSergeevitch/whales2human/pull/6), and [T-244](../failed/vowel-move.md)), across all 27 `.mat` files in `S06` v2, **`sw16_133bprh13.mat`** and **`sw16_134aprh13.mat`** have `fs = 12.5 Hz` while the remaining 25 files sample at `10.0 Hz`. Any script indexing those two arrays by `t * 10` silently shifts kinematics by 25%.
3. **Workbook cleanliness (`S81A` `Shane_Annotations.xlsx`, `SHA-256 88f7651e...`):**
   - Contains `3,948` valid codas (`3,951` raw rows) across 14 dates (`13` overlapping `S01`, plus `135` rows of `sw103a` on `2016-04-12`, of which `134` appear in pinned [S19A](../../SOURCES.md#s19a-retagged-deployment)), and `22,023` finite positive IPIs after excluding **`349` `Inf` values**.
   - Across the 5 simultaneous tag pairs, `51` shared codas are labeled `Whale == 1` on **both** tags (`37` on `sw119`, `8` on `sw090`, `6` on `sw091`), flagging local role-attribution ambiguity.

### 2. Cross-tag IPI within-coda drift: no coda-to-coda agreement, shared average shift open

- On single-tag finite Role-1 codas (`n = 1,421`, `>= 3` IPIs), `IPI_last - IPI_first` has a small negative shift (median **`-0.0083 ms`**, Wilcoxon `p = 5.03e-13`).
- On **`375` clean finite shared codas** recorded simultaneously on two paired tags (`1.5 <= med IPI <= 8.0 ms`, `|drift| < 1.5 ms`), coda median IPI shows moderate linear correlation (**Pearson `r = +0.3229`**, `p = 1.51e-10`) and strong rank correlation (**Spearman `rho = +0.8785`**, `p = 1.07e-121`).
- **What the cross-tag correlation tests (coda-to-coda agreement):** Testing whether *coda-to-coda variation* in `IPI_last - IPI_first` agrees across the two simultaneous tags yields zero agreement (**Pearson `r = +0.00298`**, `p = 0.9542`; **Spearman `rho = +0.0710`**, `p = 0.1703`), showing that per-coda differences do not transfer between tags (consistent with the aspect/measurement variability warned of in `#85`).
- **Shared average shift on both tags (cause left open):** That correlation does **not** test whether an average shift is absent. In the same **`375`** shared codas, both tags independently show the same small negative median shift: **Tag A median `-0.0083 ms`** (mean `-0.0120 ms`, Wilcoxon **`p = 0.0120`**) and **Tag B median `-0.0083 ms`** (mean `-0.0062 ms`, Wilcoxon **`p = 2.96e-05`**), matching the sign and magnitude of the single-tag result. The cause of this shared average shift therefore remains **open** and is neither ruled out nor attributed here.

### 3. Two-tag NTP acoustic rangefinder (`2d/c`) — open hypothesis with explicit geometry and attribution limits

On the 5 simultaneous paired deployments (`sw119a/b` SALLY+TBB, `sw078a/c` FORK+TWEAK, `sw090a/b` PINCHY+FORK, `sw091a/b` TBB+SAM, `sw133a/b` JOCASTA+JONAH), independent emitter agreement (`Emitter = A` iff Tag A `Whale == 1` and Tag B `!= 1`; `B` iff reversed) cancels clock offset and exposes linear quartz clock drift (`+20.3` to `+48.8 ms/hr` on multi-bout pairs; `+335.6 ms/hr` on the 16-coda `sw078a/c` subset). Merged [T-297](pair-range.md) ([#297](https://github.com/DenisSergeevitch/whales2human/pull/297)) measured this same two-way arrival-difference quantity on the same tag pairs (`0.4-2.7 m` within bouts) and noted two competing readings: a close, nearly symmetric arrangement, or one source credited to both whales. Merged [T-747](pair-voice.md) ([#747](https://github.com/DenisSergeevitch/whales2human/pull/747)) then tested that single-source rival date by date using click IPI.

| Date and whales | Tags | Shared (`A`, `B`, `both1`) | Drift | Global NTP `d` (no-drift) | 4-ts beats | `d < \|dDepth\|` | `ICI <= 2 ms` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2014-04-29` SALLY + TBB | `sw119a/b` | `92` (`21`, `16`, `37`) | `+48.8 ms/hr` | `0.2 m` (`9.5 m`) | `3` | `2 / 3` | `1 / 3` |
| `2015-03-19` FORK + TWEAK | `sw078a/c` | `16` (`5`, `3`, `0`) | `+335.6 ms/hr` | `32.9 m` (`38.1 m`) | `0` | — | — |
| `2015-03-31` PINCHY + FORK | `sw090a/b` | `240` (`78`, `19`, `8`) | `+20.3 ms/hr` | `0.3 m` (`-29.6 m`) | `4` | `3 / 4` | `0 / 4` |
| `2015-04-01` TBB + SAM | `sw091a/b` | `67` (`29`, `30`, `6`) | `+22.5 ms/hr` | `1.9 m` (`1.7 m`) | `19` | `8 / 19` | `14 / 19` |
| `2016-05-12` JOCASTA + JONAH | `sw133a/b` | `9` (`9`, `0`, `0`) | — | — | `0` | — | — |
| **Pooled 4-timestamp beats** | **3 pairs** | — | — | **med `0.88 m`** (`IQR 0.29-2.73`) | **`26`** | **`13 / 26`** | **`15 / 26`** |

- **Why absolute ranging accuracy is NOT yet established at meter scale (and date-by-date attribution rival):**
  - On **`13 / 26`** 4-timestamp beats (`12 / 26` when evaluating both depths on the same clock), acoustic `d` is smaller than independent vertical separation `|p_A - p_B|` (including `0.15 m` vs `1.80 m` on `sw090a` and `-0.31 m` vs `1.82 m` on `sw091a`). Two distinct explanations apply across the three dates, following [T-297](pair-range.md) and [T-747](pair-voice.md):
    - **1 April 2015 (`sw091a/b`, `19` beats, `8` with `d < |p_A - p_B|`):** [T-747](pair-voice.md) rules out one source credited to both tags on this date (click IPI tracks the credited coda, and voice-verified links yield `q = +1.89 m`, SE `0.27`, in line with our `1.9 m`). Close formation is therefore supported on **1 April**, where the remaining `8 / 19` `d < |p_A - p_B|` beats reflect meter-scale source-to-tag geometry (~2-3 m between the nasal sound generator and dorsal DTAG) plus ~1-2 ms onset-picking error.
    - **31 March 2015 (`sw090a/b`, `4` beats, `3` with `d < |p_A - p_B|`) and 29 April 2014 (`sw119a/b`, `3` beats, `2` with `d < |p_A - p_B|`):** If both codas of a beat come from **one source credited to both tags**, the two one-way arrival differences cancel, directly predicting `d` near `0`, negative `d` under picking error, and `d < |p_A - p_B|` regardless of true separation. On 31 March, [T-747](pair-voice.md) separates `FORK`'s bout from `PINCHY`'s bouts (`q = +0.11 m` with ~`+/-1.3 m` bout scatter) rather than individual codas; on 29 April, [T-747](pair-voice.md) is inconclusive (and our table also shows `37 / 92` shared codas credited to `Whale == 1` on both tags). For these `5` beats on 31 March and 29 April, **one source credited to both tags** remains an open rival, so the "close formation" reading is limited to **1 April**.
  - **Post-hoc barometer correlation and sensitivity:** Acoustic `d` correlates with `|p_A - p_B|` at `r = +0.8320` (`p = 1.00e-05`) on `sw091a/b` (`n = 19`) and `r = +0.8044` (`p = 7.35e-07`) pooled (`n = 26`), **but** excluding `sw091` bout 13 reduces pooled `r` to **`+0.4019` (`p = 0.123`, `n = 16`)**. Under a strict `<= 2 ms` ICI match filter, `15 / 26` beats survive (`14/19` on `sw091`, `0/4` on `sw090`).
  - On `FORK+TWEAK` (`sw078a/c`), all 3 B-codas precede all 5 A-codas in alternating bouts, so the estimate (`32.9 m` with drift vs `38.1 m` median / `39.4 m` mean without drift) depends on the clock model.
- **Causal test (`|dt_emit| < d/c`):** Both under the original `da9c1db` criterion (`|dt_emit| + 0.015 < d/c` with physically valid `d` consistent with `|p_A - p_B|`) and under a post-hoc `> 25 m` eligibility screen, **`0 / 26`** 4-timestamp beats qualify (`0 / 26` also satisfy raw `|dt_emit| < d/c`, because travel time at `0.9-4.0 m` is only `0.6-2.6 ms`). The faster-than-sound causal test therefore remains **untested** and requires paired tags or localized arrays separated by `>= 100 m`.

### 4. Receiver-position bias, Boyle depth control, partner-label sensitivity, and selection-filter null

To avoid double-counting simultaneous paired tags (`21` shared chorus beats across `sw090` and `sw091`) and to audit partner-label pooling (where `extract_chorus_runs` combines all `Whale != 1` rows in a bout into one partner, causing **`13 / 79` runs (`81 / 410` beats)** on 1-tag/day to mix more than one `Whale != 1` label), we report **all four** run definitions side by side:

1. **All tags (pooled `Whale != 1`):** `93` runs, `478` beats (`13` mixed-partner runs, `81` beats).
2. **1 tag per date (pooled `Whale != 1`):** `79` runs, `410` beats across `13` dates (`13` mixed-partner runs, `81` beats).
3. **1 tag per date (pure single-partner runs, excluding the `13` mixed-partner runs):** `66` runs, `329` beats (`263` intervals).
4. **1 tag per date (per-partner extraction, strictly one `Whale != 1` label per run):** `84` runs, `413` beats (`329` intervals; `21` Role-1 beats participate in concurrent runs with two distinct partner labels).

| Metric | All tags (pooled, `93` runs / `478` beats) | 1 tag/day (pooled, `79` / `410`) | 1 tag/day (pure single-partner, `66` / `329`) | 1 tag/day (per-partner, `84` / `413`) |
| --- | --- | --- | --- | --- |
| Role 1 leads (date-boot 95% CI) | `232/478` (`48.5%`, `42.1-60.6%`) | `201/410` (`49.0%`, `42.2-62.8%`) | `156/329` (`47.4%`, `37.1-64.0%`) | `198/413` (`47.9%`, `40.8-62.6%`) |
| Partner leads / ties | `244` (`51.0%`) / `2` | `208` (`50.7%`) / `1` | `172` (`52.3%`) / `1` | `214` (`51.8%`) / `1` |
| Lead persistence (`R1` + `P`) | `265/382` (`69.4%`: `129` + `136`) | `234/330` (`70.9%`: `115` + `119`) | `189/262` (`72.1%`: `88` + `101`) | `244/328` (`74.4%`: `116` + `128`) |
| Boyle + phase OLS `R^2` (`n` ivs) | `2.76%` (`n = 385`) | `4.03%` (`n = 331`) | `6.98%` (`n = 263`) | `5.90%` (`n = 329`) |
| Tempo `r`: raw -> OLS -> within-bout | `+0.9151 -> +0.9136 -> +0.8939` | `+0.9102 -> +0.9076 -> +0.8857` | `+0.9225 -> +0.9186 -> +0.8941` | `+0.9286 -> +0.9249 -> +0.9091` |
| Shallow (`<30 m`) / Deep (`>=50 m`) residual `r` | `+0.9209` (`200`) / `+0.9094` (`172`) | `+0.9132` (`182`) / `+0.9091` (`137`) | `+0.9118` (`144`) / `+0.9396` (`113`) | `+0.9227` (`178`) / `+0.9286` (`140`) |
| `2014-2015` / `2016` residual `r` | `+0.9133` (`358`) / `+0.9187` (`27`) | `+0.9067` (`304`) / `+0.9187` (`27`) | `+0.9181` (`236`) / `+0.9243` (`27`) | `+0.9250` (`302`) / `+0.9221` (`27`) |
| **500 selection-preserving shift null med `r`** | **`+0.8440`** (`0.775-0.894`, `p = 0.006`) | **`+0.8443`** (`0.742-0.895`, `p = 0.006`) | **`+0.8334`** (`0.673-0.902`, `p = 0.010`) | **`+0.8435`** (`0.753-0.904`, `p = 0.002`) |

- **Critical methodological qualification on `r = +0.91` to `+0.93`:** Re-running the full `|e| <= 1.0 s`, `1.5 <= dt <= 8.0 s` chorus-run filter on cyclically shifted partner trains yields a mechanical selection baseline that **already exceeds the original `da9c1db` `r >= 0.80` threshold**: median **`+0.844`** pooled (`95%` interval `0.742-0.895`, med `130` vs `331` intervals), **`+0.833`** on pure single-partner runs (`0.673-0.902`, med `81` vs `263` intervals), and **`+0.844`** under per-partner extraction (`0.753-0.904`, med `115` vs `329` intervals). Observed tempo coupling exceeds its matching selection-preserving null in all three 1-tag/day specifications (`p = 0.006`, `0.010`, and `0.002`, `500` reps), and hydrostatic pressure (`1-28 atm`) explains `4.0-7.0%` of beat-period variance, **but** filtered `r` alone cannot partition active beat-to-beat tracking from shared bout pacing, and depth is measured on the tagged wearer only.
- **Receiver bias:** Point estimates sit near 50/50 across all specifications (`47.4-49.0%` Role 1 vs `50.7-52.3%` partner), with symmetrical persistence (`88` vs `101` pure; `116` vs `128` per-partner), though date-cluster bootstrap 95% CIs (`37.1-64.0%` pure; `40.8-62.6%` per-partner) remain wide enough that modest directional asymmetries cannot be ruled out on 13 dates alone.

#### Per-date breakdown (1-tag-per-date deduplicated, pooled)

| Date | Role 1 leads | Partner leads | Role 1 % | Intervals | Median depth | Raw tempo `r` |
| --- | --- | --- | --- | --- | --- | --- |
| `2014-04-16` | `7` | `3` | `70.0%` | `7` | `130.5 m` | `+0.984` |
| `2014-04-24` | `3` | `0` | `100.0%` | `2` | `273.1 m` | — |
| `2014-04-29` | `1` | `3` | `25.0%` | `3` | `5.1 m` | — |
| `2015-03-02` | `79` | `106` | `42.7%` | `153` | `14.7 m` | `+0.905` |
| `2015-03-19` | `11` | `12` | `47.8%` | `18` | `6.0 m` | `+0.941` |
| `2015-03-26` | `51` | `19` | `72.9%` | `56` | `13.9 m` | `+0.873` |
| `2015-03-31` | `13` | `21` | `38.2%` | `28` | `15.6 m` | `+0.853` |
| `2015-04-01` | `9` | `15` | `37.5%` | `20` | `156.0 m` | `+0.973` |
| `2015-04-07` | `4` | `7` | `36.4%` | `9` | `92.9 m` | `+0.946` |
| `2015-04-10` | `6` | `4` | `60.0%` | `8` | `171.2 m` | `+0.375` |
| `2016-04-12` | `9` | `6` | `60.0%` | `11` | `89.4 m` | `+0.751` |
| `2016-05-12` | `5` | `6` | `45.5%` | `9` | `84.5 m` | `+0.554` |
| `2016-05-13` | `3` | `6` | `33.3%` | `7` | `44.0 m` | `+0.978` |

### 5. Exploratory buoyancy glide-vs-stroke sensitivity check (underpowered on mutually confirmed pairs)

- Using `0.10-0.45 Hz` bandpass `pitch` Hilbert amplitude as an indirect proxy for fluking (`< 1.4°` gliding vs `>= 1.4°` stroking) on 1-tag/day pooled runs, tempo correlation stays comparable across single-tag gliding (`n = 123`, `r = +0.8940`, `med |e| = 286.8 ms`), strict deep gliding (`< 1.0°`, `n = 75`, `79.4 m`, `r = +0.8516`), and stroking (`n = 208`, `r = +0.9171`, `341.0 ms`), and remains similar on pure single-partner runs (`< 1.4°`: `n = 98`, `22.9 m`, `med |e| = 317.6 ms`, `r = +0.9078`; `>= 1.4°`: `n = 165`, `15.7 m`, `348.3 ms`, `r = +0.9299`), as well as across paired `mixed_SG` beats (`n = 31` beats, `25` intervals, `med |e| = 125.9 ms`, `r = +0.9662`).
- **Crucial sample-size limit:** Requiring strict mutual two-tag confirmation of **both** caller roles leaves only **`4` unique `mixed_SG` beats** (`2` confirmed intervals). Therefore, Test 1D is **underpowered** and cannot by itself rule out a locomotor pacemaker without larger dual-tagged datasets and direct stroke detection.

## How to reproduce

Requires local copies of [S81A](../../SOURCES.md#s81a-april-annotations) `Shane_Annotations.xlsx` (SHA-256 `88f7651e...`), [S01](../../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv` (`1856c8bf...`), and the 27 [S06](../../SOURCES.md#s06-depth-and-posture) v2 `.mat` files, plus Python 3 with `numpy` and `scipy`:

```bash
python3 -I experiments/ntp_rangefinder_controls.py \
  --shane /path/to/Shane_Annotations.xlsx \
  --s01 /path/to/sperm-whale-dialogues.csv \
  --s06 /path/to/S06_mat_dir \
  --null-reps 500
```

[Inputs and credit](../../SOURCES.md) - [Log](../../LOG.md) - [Participation rules](../../AGENTS.md)
