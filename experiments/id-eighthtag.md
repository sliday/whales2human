# The two-feature forecast fails one transfer to a 2015 stereo tag

[Plan 8bfd513c7](id-eighthtag-plan.md) · [Support](id-eighthtag-support.csv) ·
[Decisions](id-eighthtag-decisions.csv) · [Strata and omissions](id-eighthtag-summary.csv) ·
[Channel agreement](id-eighthtag-agreement.csv).

**The planned criterion failed.** In 67 sw061b windows on March 2, 2015,
both [#2255](https://github.com/DenisSergeevitch/whales2human/pull/2255)
models improved on seventh-peak contrast when the log height gap to
the eighth survivor was added. The model from Remote still had higher
Brier error than predicting its training fraction of complete sets.
The model from S04 beat both controls. Gap alone, a post hoc model in
the earlier work and a separate planned diagnostic here, had lower
error than either two-feature forecast on channel one.

| Channel | Train | Complete | Prevalence | Contrast | Contrast + gap | Gap alone |
|---|---|---:|---:|---:|---:|---:|
| 1 primary | S04 |28/67|.2620|.3003|.1628|.1287|
| 1 primary | Remote |28/67|.2475|.3837|.2639|.1269|
| 2 | S04 |26/67|.2653|.2899|.1673|.1464|
| 2 | Remote |26/67|.2387|.3841|.2701|.1480|

Lower Brier is better. Leave one of five activity clusters out.
The primary S04 model beats prevalence by .0834 to .1256 in every
case. The Remote model does so only after removing cluster 0 or 2.
Gap alone ranges from .1143 to .1413 for S04 and .1096 to .1408 for
Remote, below prevalence throughout. These are repeated observations
on one day and a single device. They cannot establish calibration on
other deployments.

## What the two channels share

Seven peaks recovered all seven isolated worksheet marks within
2 ms on both channels in 25 windows, only channel one in three,
only channel two in one and neither in 38. Gaps have Spearman
correlation .909 and median absolute difference .0421 log units.
Correlation ranges from .891 to .930 after dropping each cluster.
Both channels vary and differ samplewise in every context. They
observe the same activity, with the same supplied count, time bounds
and labels. Shared success or failure cannot identify the emitter,
confirm annotation accuracy or establish that a tag wearer called.

## Coverage and provenance

Use the inferred [#914 sequence](stereo_caller_label.py) joining
Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment) with
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips). Of
7,164 tag-wide marks, 6,868 passed 10 ms isolation. The first
eligible window in each connected crop component gave 74 of 148
components. Three channel-one cases clipped. The remaining 71 match
a local grouping audit exactly. Four double-row windows ran past
the crop end on the expanded grid (1244, 1245, 1269, 1388).
No padding or substitution. Seventeen one-row and 50 two-row windows
remained. Both channels had eight usable survivors and positive
medians throughout. No selected seven-peak cut clipped.

The 219 S07 WAV digests share none of the 60 source audio file
digests. The 2015 test predates Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings) in May 2018 and Project CETI,
DSWP and University of Haifa [S62R](../SOURCES.md#s62r-remote-codas)
in 2022–23. Different rates and file digests cannot rule out partial
reuse on their own. The recording dates support distinct events.
No time-forward deployment claim is possible with these training dates.

## Replay

Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile 0.13.1. Use
[stereo inputs](stereo-caller-label.sha256) and the [pinned #2255
decisions](https://github.com/alitsvin/whales2human/blob/328f4cdddf73783b54e8e0f1deb13e8124233375/experiments/id-eighthpeak-decisions.csv)
under ../inputs. The main script reconstructs support and verifies
the published forecasts on both earlier panels. A separate masking
and BFGS check verifies all 134 pick sets and Brier totals to 1e-7.

```sh
set -eo pipefail
table=../inputs/id-eighthpeak-decisions.csv
python3 -IB experiments/id_eighthtag.py ../inputs "$table" | cmp - experiments/id-eighthtag-results.txt
python3 -IB experiments/id_eighthtag_check.py ../inputs "$table"
git diff --exit-code -- 'experiments/id-eighthtag-*.csv'
```
