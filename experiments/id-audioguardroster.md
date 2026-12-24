# Removing companions adds one searchable outsider clip

Only **13 of 1,502** additional broad comparisons have a frozen
#2540 cutoff for their exact reference pair and test day. Both
searches can evaluate six, all on the same outsider clip 209 on
3 February 2005. Both abstain on all six. This cannot establish
robustness to removing the companion requirement.

[Plan](id-audioguardroster-plan.md) · [Coverage by day](id-audioguardroster-support.csv) · [Additional groups](id-audioguardroster-additions.csv)

| Panel and selection | Structural | Missing pair/day | Insufficient prior dates | Calibrated | Both searches |
|---|---:|---:|---:|---:|---:|
| Broad paired |3627|0|1874|1753|1021|
| Broad added |1502|1448|41|13|6|
| Unmixed paired |69|0|35|34|20|
| Unmixed added |126|126|0|0|0|

Holding the original query clips fixed, removing the need for an
opposite-role companion adds 469 member and 1,033 outsider slots
before calibration. The seven calibrated member comparisons use
January 23 references against clips 209 and 218. Height abstains
and the interval guard lacks prior reference history. The six
outsider comparisons use February 2 references for 5130 and 5561.
No test label selected a cutoff. We reconstructed every existing
threshold from earlier dates and excluded both reference components.
The original set of permissible pair/day keys still depends on
labelled companions. Missing keys remain unscored.

## No change in issued names

[Day and component results](id-audioguardroster-summary.csv) · [Group changes](id-audioguardroster-changes.csv)

Numbers are hits / wrong member names / outsider errors for both
the paired and expanded selections. Only abstentions increase.

| Selection | Paired → expanded | Height | Intervals | Agreement |
|---|---|---|---|---|
| Broad calibrated |1753 → 1766|124/37/78|161/8/44|67/0/18|
| Broad common |1021 → 1027|103/16/36|161/8/44|67/0/18|
| Unmixed calibrated |34 → 34|5/1/15|5/0/8|5/0/8|
| Unmixed common |20 → 20|5/0/8|5/0/8|5/0/8|

One decision per query, reference date and name pair with a single
issued name and ≥2 winning components adds three abstaining groups
to 82 broad groups, one to 37 on common support. No existing group
changes. Broad height, intervals and agreement retain 0/0/1, 0/0/0
and 4/0/2 respectively. Unmixed retains 1/0/0 for each. The two
agreement errors reuse the acoustic inputs of hits (audioguardoverlap
c8d1d40c4). A prospective test needs a gallery fixed independently
of companion availability, with calibration for all eligible pairs.
These are conditional catalogue comparisons without source attribution.

## Replay

[Code](id_audioguardroster.py) checks hashes and reproduces all
previous decisions. Use [the main replay inputs](id-audioabsent.md#local-verification) and save [guard clips](https://github.com/alitsvin/whales2human/blob/5a833b671ca2eef5c6fc4c523a1ed34c20884b20/experiments/id-audiorhythmguard-clips.csv) under `../inputs/`. Tables come from audioabsent d9db9feeb,
audiolink 10b8baa60, audioscreen d85428cce, audiopeakcut e169736df,
audiorhythmguard 120984b4a and audioguardreject 0d75c01c7.
Credit to the Dominica Sperm Whale Project via Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) and Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audioguardroster.py ../inputs
```
