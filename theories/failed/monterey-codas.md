# Quiet Monterey Bay samples show no excess of coda-like patterns; busy minutes stay untested by the share rule and open

T-1568 · @crimeacs · [#1568](https://github.com/DenisSergeevitch/whales2human/pull/1568)

**Exploratory. No excess over gap-shuffled controls in `4–49` click minutes; busy (`50–399` click) minutes are untested by the share rule and remain open.** New codas matter most to this project when a second whale can be followed. Before anyone spends time on the MBARI Monterey archive, we asked whether short samples from it hold coda-like patterns above chance.

We took one 60-second sample every four hours from the `256 kHz` MARS hydrophone (`2015–2026`, `22,748` samples; `monterey_clicks.parquet`, SHA-256 `39123726b970f16a6cb0d4277a1bcb9cbe5877a5049b38af2a1a85faf94a6f12`, holds these and five trial windows, which `search.py` leaves out). [mars_scan.py](../../experiments/monterey-codas/mars_scan.py) picked click times from the raw public MBARI WAVs: for each `(date, 4-hour UTC slot)` it takes the first WAV file and fetches `60 s` starting at `at = 60 s`; applies a 4th-order zero-phase Butterworth bandpass (`2–20 kHz`, `sosfiltfilt`) with a `1 ms` max-envelope; detects clicks via `scipy.signal.find_peaks` at `height = 8 × median(env)` and `distance = 40 ms` (storing up to the first `400` click times); and separately counts `38 kHz` echosounder pings via a `36–40 kHz` 4th-order Butterworth `1 ms` envelope at `height = 20 × median(env)` and `distance = 300 ms`. A minute is flagged by:
- **Share rule:** at least two isolated groups (`4–20` clicks, internal gaps `<= 0.6 s`, `> 0.6 s` clear margins, median ICI `0.03–0.4 s`) hold at least `60%` of the minute's clicks.
- **Rhythm rule:** at least two such groups match a held-out [Dominica](../../SOURCES.md#s01-dominica-dialogues) (`S01`) coda rhythm (same click count, duration `0.15–3.0 s`, every normalized gap within `15%`).

## Real minutes vs. 50 gap-shuffles

| Clicks in minute | Samples | Rule | Real flagged | Shuffled ×50 mean `[min–max]` |
| --- | ---: | --- | ---: | ---: |
| `0–3` | 21,143 | share / rhythm / either | 0 (none possible) | — |
| `4–49` | 1,325 | **share** | 123 (`9.3%`) | 146.9 `[132–161]` |
| `4–49` | 1,325 | **rhythm** | 20 (`1.5%`) | 27.0 `[16–40]` |
| `4–49` | 1,325 | either | 131 (`9.9%`) | 155.1 `[139–170]` |
| `50–399` *(busy)* | 271 | **share** | 53 (`19.6%`) | 86.0 `[77–98]` |
| `50–399` *(busy)* | 271 | **rhythm** | 25 (`9.2%`) | 45.9 `[34–57]` |
| `50–399` *(busy)* | 271 | either | 64 (`23.6%`) | 110.9 `[101–123]` |
| `>= 400` | 9 | — | not searched | — |

## Planting check: before planting, after planting, and after shuffling planted minutes

Because the verdict compares real minutes against gap-shuffled minutes, the planting check must shuffle the planted minutes too (`n = 300` sampled for `0–3` and `4–49`; all `271` for `50–399`; `20` gap-shuffles per planted set, split by rule):

| Click band (`n`) | Rule | Before planting | +3 codas planted | +3 codas shuffled ×20 `[range]` | +6 codas planted | +6 codas shuffled ×20 `[range]` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `0–3` (`300`) | **share** | 0.0% | 100.0% | 66.8% `[62.3–71.3%]` | 99.7% | 92.7% `[89.3–96.0%]` |
| `0–3` (`300`) | **rhythm** | 0.0% | **98.7%** | **1.2%** `[0.3–2.0%]` | **100.0%** | **2.7%** `[0.7–4.3%]` |
| `4–49` (`300`) | **share** | 10.7% | 68.0% | 44.4% `[41.7–47.7%]` | 88.0% | 69.2% `[64.0–74.3%]` |
| `4–49` (`300`) | **rhythm** | 1.0% | **86.3%** | **4.1%** `[2.7–6.3%]` | **98.3%** | **6.3%** `[4.3–8.7%]` |
| `50–399` (`271`) | **share** | 19.6% | **22.5%** | **35.9%** `[29.9–39.5%]` | **27.3%** | **41.1%** `[38.0–43.9%]` |
| `50–399` (`271`) | **rhythm** | 9.2% | **47.6%** | **12.9%** `[11.1–14.8%]` | **64.6%** | **12.0%** `[8.9–15.5%]` |

## What was actually detectable

- **`0–3` clicks (`21,143` minutes):** Planting 3 codas gives `+97.5 pp` rhythm separation (`98.7%` vs `1.2%` shuffled), and real quiet minutes have `< 4` clicks so none can hold a 4-click coda.
- **`4–49` clicks (`1,325` minutes):** The rhythm rule cleanly separates planted codas from shuffled planted minutes (`86.3%` vs `4.1%`, `+82.2 pp` for 3 codas; `98.3%` vs `6.3%` for 6 codas). Real minutes show `20` rhythm flags vs `27.0 [16–40]` shuffled — so roughly `>= 25` genuine 3-coda minutes (at `+82.2 pp` net lift) would have pushed real rhythm flags above the `40` upper 50-shuffle bound, whereas a few isolated coda minutes would remain indistinguishable from noise.
- **`50–399` clicks (`271` busy minutes) — untested by share, open on rhythm:** On the **share rule**, shuffling planted minutes flags *more* windows than planting (`35.9%` vs `22.5%` for 3 codas; `41.1%` vs `27.3%` for 6 codas), so the share rule is completely blind in busy minutes. On the **rhythm rule**, planted codas do separate (`47.6%` vs `12.9%` for 3 codas, `+34.7 pp`), but real busy minutes sit well *below* shuffled (`25` vs `45.9 [34–57]`, because clustered bursts/pings spread into false coda-like groups when shuffled), meaning dozens of genuine 3-coda busy minutes could still sit below the shuffle range. Busy minutes are therefore **untested by the share rule and remain open**.

## The first search was blind

Our first rule asked for three or more groups well above the same minute with shuffled gaps. It flagged no real minute, but it also flagged `0%` of quiet minutes with ten real codas planted in them. We keep [first_search.py](../../experiments/monterey-codas/first_search.py) as a warning: plant known signals and shuffle the planted controls before reporting a null.

## Archive traceability and limits

- [sample_windows.csv](../../experiments/monterey-codas/sample_windows.csv) lists the exact MBARI `pacific-sound-256khz-{year}` S3 bucket, WAV object key, `start_s`, and `256 kHz` sample offset for **all `1,325` minutes with `4–49` clicks** (including unflagged minutes, so missed clicks can be checked) plus all `64` flagged busy (`50–399` click) minutes (`1,389` rows total).
- [click_times_4_49.csv](../../experiments/monterey-codas/click_times_4_49.csv) holds the click times of those `1,325` minutes in milliseconds (`19,545` numbers), so the shuffled range can be rerun without a download. They are derived from MBARI Pacific Ocean Sound Recordings, CC BY 4.0.
- Until 23 December 2026 the totals included five windows from a trial run of the picker: one in the `4–49` band, one in the busy band and three without clicks. None was flagged.
- [mars_scan.py](../../experiments/monterey-codas/mars_scan.py) is committed in full (`2–20 kHz` 4th-order Butterworth `sosfiltfilt` `1 ms` envelope, `height = 8 × median`, `distance = 40 ms`, `36–40 kHz` ping counter at `20 × median` / `300 ms`, first WAV per 4-hour slot starting at `60 s`), so click extraction from raw MBARI S3 WAVs is end-to-end inspectable and replayable (Note: its `distance = 40 ms` floor excludes clicks closer than `40 ms`, and its `times[:400]` cap truncates minutes above `400` clicks).
- Codas were planted as click times, not as acoustic waveforms; faint codas missed by the `8 × median` threshold or `< 40 ms` clicks would not appear. No caller, listener, or behavior is involved.

**What would reopen it:** checking the `64` flagged busy minutes in `sample_windows.csv` by ear against MBARI originals, lowering the click threshold or `40 ms` peak spacing, or continuous broadband listening on days when sperm whales are confirmed nearby.

[Reproduce](../../experiments/README.md#codas-in-monterey-samples) · Source: [S470M](../../SOURCES.md#s470m-monterey-recordings), [S01](../../SOURCES.md#s01-dominica-dialogues)
