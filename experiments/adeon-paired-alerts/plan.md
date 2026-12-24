# [T-1152] Do ADEON stations flag the same hours?

@SeiOkami with OpenAI Codex · 2026-12-24 · exploratory worksheet audit.

## Question

Do Blake Escarpment (BLE) and Savannah (SAV) produce at least two extra joint automated sperm-whale alert hours per 100 station alert rows at their nominal UTC-hour alignment? Broad shared activity can raise both stations' alert totals in the same time band without aligning individual hours. Use within-band phase shifts to test that rival. [T-1152](../../theories/current/adeon-onsets.md) used the worksheets for candidate selection. [#2361](https://github.com/DenisSergeevitch/whales2human/pull/2361) merged consecutive unconfirmed alerts at one station. The deciding observation here is co-flagging between stations at their original alignment after fixing both local alert streams. [#2078](https://github.com/DenisSergeevitch/whales2human/pull/2078) reweighted click-pair results and [#2081](https://github.com/DenisSergeevitch/whales2human/pull/2081) linked catalogue rows.

## Inputs and clock

Use Bruce Martin and Jennifer Miksis-Olds' [ADEON Hourly Presence Worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), accompanying [Kowarski et al.](https://doi.org/10.1111/mms.12962). Check the four `ADEON3_2018-11_{BLE,SAV}.csv` and `ADEON4_2019-10_{BLE,SAV}.csv` hashes in [the manifest](../adeon-listener.sha256). [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) lists CC BY 4.0. [SAONP](../../SOURCES.md#saonp-adeon-presence) records missing API license fields. Publish original analysis and aggregates only. Both campaigns were used by #2361 and earlier ADEON work. There is no holdout, fitting, or audio input. Pre-plan inspection checked hashes, UTC ranges, duplicate keys and binary field availability without comparing alert values.

Parse UTF-8 CSV with optional BOM. Use `Time(UTC)` as `YYYY-MM-DD HH:MM`, accepting an unpadded hour. Require exactly one `AutomatedSpermWhale(` header prefix and abort on pin, clock, header, or within-file duplicate UTC-hour errors. The minute phases are BLE/SAV 56/52 and 57/53 in ADEON3 and ADEON4 respectively. Abort on any deviation. Floor clocks to the UTC hour and discard both copies of every station-hour shared by campaigns. Pair stations within campaign on the resulting hour key. A six-hour cell is campaign, UTC date and integer hour divided by six and rounded down. Score only cells with all six matched hours and exact `0` or `1` for both stations throughout. Exclude incomplete cells and enumerate exclusions. Metadata predict 1,404 and 1,514 complete cells before scoring. The audit is retrospective after both sheets are available.

## Comparisons and verdict

For each cell let `x_i` and `y_i` denote BLE and SAV flags at its six hours, `i=0..5`. The observed count is `sum(x_i*y_i)`. For the rival, pair `x_i` with `y_(i+k) mod 6` for each `k=0..5` and average the six counts. This preserves the flags' circular order and gives expectation `sum(x)*sum(y)/6`. Sum counts within campaign and divide by total `sum(x)+sum(y)` across its eligible cells, times 100. Weight both campaigns equally and report each observed rate, expected rate and difference. Use no tie break and count ties as zero excess.

As a guard against a broad peak, use interior hours `i=1..4` in the same cells. Contrast `x_i*y_i` with the mean of `x_i*y_(i-1)`, `x_i*y_(i+1)`, `y_i*x_(i-1)`, and `y_i*x_(i+1)`. Sum each and divide by the sum of `x_i+y_i` over those interior hours, times 100. Average the two campaign differences equally. A zero denominator makes the corresponding contrast undefined.

An informative cell has between one and five flags inclusive at each station. Require at least 20 informative cells overall, four per campaign, and eight distinct informative blocks. Group all cells in consecutive 28-day UTC blocks anchored at 2018-11-05 00:00. Resample the sorted nonempty blocks jointly for both stations and campaigns. Use Python `random.Random(115275)`, sampling the original block count per draw with replacement. Take the first 2,000 draws with positive primary campaign denominators within 2,200 attempts. Use one-based sorted ranks 50 and 1,950 for the descriptive 95% interval. Report each single-block deletion and both single-campaign contrasts. Keep cellwise positive, tied and negative deviations in a local ledger.

Support material excess when floors and resampling succeed, the primary difference is at least +2, the interval lower bound exceeds zero, both campaign and every single-block deletion difference exceed zero, and the adjacent-lag difference exceeds zero. With adequate primary support and resampling, an upper bound below +2 rules out that material excess for the stated comparison. Otherwise report inconclusive.

## Limits and replay

An unflagged row describes detector output. Manual review covered about 0.5% of the archive, according to the worksheet README. Flag alignment cannot determine whale presence or absence, continuous recording coverage, acoustic synchrony or whether different whales, shared noise, or duty cycles produced the alerts. The four-minute difference between row stamps remains. The unit is a pair of nominal worksheet hours.

Run `python -I -X utf8 experiments/adeon-paired-alerts/run.py --inputs INPUT_DIR`. Independently rerun `python -I -X utf8 experiments/adeon-paired-alerts/check.py --inputs INPUT_DIR`. Both use the standard library. The checker reconstructs keys and explicitly counts the six phases, then verifies denominators, contrasts, block influence, interval and decision.
