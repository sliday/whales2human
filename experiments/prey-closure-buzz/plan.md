# T-624 · Does prey-return closing speed improve a forecast of the next feeding buzz?

Frozen 2026-12-24 · @SeiOkami with OpenAI Codex · exploratory follow-up to [T-624](../../theories/failed/echo-pace.md).

Does faster closure on an already marked sonar return improve the forecast of the focal whale entering a marked feeding buzz in 15 s, given current range, click timing and movement? Own ongoing approach, dive context and mark selection can create apparent gains. The same nose-tagged whale emits and can receive the return. The tag arrival is a timing proxy. Reflector identity and actual perception are unresolved.

## Inputs and scope

[S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces), Tønnesen, Oliveira, Johnson and Madsen, [2020 paper](https://doi.org/10.1098/rsbl.2020.0134), Tønnesen's [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg) and [Zenodo 3981161](https://zenodo.org/records/3981161), CC0 1.0. One Azores whale `sw17_196a`, July 2017, 27 dives in one previously used encounter. Keep native data and full case rows private. Verify SHA-256 first.

| File | SHA-256 |
| --- | --- |
| `sw17_196a_data.mat` | `8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004` |
| `sw17_196a_dive.mat` | `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6` |
| `sw17_196a_echo.mat` | `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf` |

We read schemas, counts and prior reports. T-624 tested absolute delay against the next click gap. [#1906](../../theories/failed/echo-onset.md) tested trace starts and short subsequent gaps. [#2349](https://github.com/DenisSergeevitch/whales2human/pull/2349), [#2384](https://github.com/DenisSergeevitch/whales2human/pull/2384) and [#2398](https://github.com/DenisSergeevitch/whales2human/pull/2398) tested surface reassignments, bottom geometry and label turnover, respectively. Here two native ranges on one label inform an annotated behavior transition. [T-1793](../../theories/current/click-stroke.md) motivates motion-clock checks.

## Opportunities and clock

1. Pair `whale`, `diving`, `echo` by order. Require 27 each, sequential acoustic `dive_no`, matching `dive_oldno`, deployment name and identical flattened `CLclean` arrays including NaNs. Abort on mismatch. Ignore nonfinite click placeholders. Exclude dives with non-increasing finite cleaned clicks or unequal pressure/pitch lengths, `depth_fs` other than 25, or length error >1.00001 samples against `25*(dive_end−dive_start)`.
2. From each `echo.prey` cell use only rows 1 and 2, first two columns `(t, delay)` in seconds. Ignore empty/scalar cells, arrays with fewer than two rows/columns and nonfinite endpoints. Both delays in `(0,.20]`. Each native `t` must match a unique finite `CLclean` and `CLreg` time within ±.001 s, with their matches within .001 s of each other. Native emission span in `[.20,10]` s, cleaned indices strictly increasing and native arrivals `t+delay` strictly increasing. Ignore later knots and interpolated fields. Distinct cleaned matches in one dive use its tag clock without a shift.
3. Group candidates by second cleaned click `c`. Issue at `q=c+.23` s, after both marked arrivals and a tag-to-ear allowance. Require no cleaned click in `(c,q]` and the six consecutive gaps ending at `c` each in `[.15,2.50]` s. Collapse identical native endpoint quadruples to their earliest cell. Select shortest second delay, then smallest native second time, then earliest cell. Baseline uses log group count, current range `750*delay2` m, native span, the last gap, mean of six gaps, mean of latest three minus earlier three, and seconds since dive start divided by dive duration. The update adds `750*(delay1-delay2)/(t2-t1)` m/s clipped to ±20. This uses only marked history by issue, although original trace selection may use later audio.
4. Depth and pitch use linear interpolation on `dive_start+i/25`, first index zero, at `u`, `u−2`, `u−6` and `u−(t2−t1)`, where `u=q−2.04+s` and `s∈{−2,−.04,0,.04,2}` seconds. Add each current value and its three past differences. Primary `s=0`. Require finite support at every lookup and current depth >100 m for every offset. Require `q≥dive_start+30` and `q+15≤min(dive_end−30,last cleaned click)`. Retain chronological first then each `q≥previous retained q+15` per dive. Report exclusions by first gate. Motion and opportunity rules cannot use buzz marks.
5. Positive outcome is any finite native `buzz_start` in `(q,q+15]` within the same dive. Deduplicate exact starts. For the preceding-window comparison use `(t1−15,t1]` on the same rows. Negative means no annotated onset in the bounded window. Report annotated buzz intervals overlapping issue, using paired finite `[buzz_start,buzz_end]`, as an eligibility sensitivity that drops them and refits.

## Score and decision

Use identical rows for baseline and update. Each dive is scored by a model trained on all other retained dives. Give dives equal weight and cases equal weight within dive. Training standardizes predictors by weighted mean and population SD, dropping SD ≤1e−12. Fit weighted squared loss plus .05 times squared slopes, unpenalized intercept. Clip predictions to `[0,1]`. Report equal-dive Brier gain (baseline minus update), pooled gain, per-dive scores, positive-slope fold count and each fixed-prediction dive deletion. Descriptive 95% interval from 1,999 resamples of dive gains, PCG64 seed 624, linear quantiles. For 199 draws (PCG64 seed 1906), rotate closure chronologically by an independent uniform offset from 0 through size−1 within each dive and 120 s cell from dive start, ordered by dive then cell. Refit the update each draw and report add-one upper-tail fraction with ties within 1e−12. Report moved-case fraction. Repeat the model comparison for the preceding-window outcome and each motion offset.

Require ≥120 rows, ≥20 positive rows and ≥6 dives with positives. Support requires gain ≥.002, positive slope in a strict majority of folds, interval lower bound >0, rotation tail ≤.05, every deletion and clock gain >0, and positive gain larger than preceding-window gain. A nonpositive primary gain with adequate support rejects incremental prediction here. Other failures are unresolved. Report misses and clock effects. Dives provide within-encounter variation only. The archive lacks independent prey positions, blind trace assignment and an independent whale.

Python 3.11.9, NumPy 1.26.4, SciPy 1.16.2, one process and one BLAS thread. After clearance add a scorer and independent reader/recount with these entry points.

```sh
python -I -X utf8 experiments/prey-closure-buzz/run.py INPUT_DIR
python -I -X utf8 experiments/prey-closure-buzz/check.py INPUT_DIR
```
