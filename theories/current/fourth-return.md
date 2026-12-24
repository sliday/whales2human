# T02 · Does the fourth train return to the first ending?

2026-12-23 · @Nafarion with OpenAI Codex · [#1841](https://github.com/DenisSergeevitch/whales2human/pull/1841)
· exploratory · **inconclusive**.

One date can change the answer. The rule required five. In the corrected
Dominica sample 1,658 windows reduce to a single piece where the count
could move. Even the maximum gives an upper tail of .381.

## The question

Divide the final gap of a train by the mean earlier gap. Below .8 is
short, above 1.25 long, otherwise middle. After three different labels
X Y Z, does the fourth return to X more often than shorter patterns
predict? Count XYZX across all windows of four inside disjoint pieces
of up to 24. Break after invalid trains and onset gaps over ten seconds.
Give equal weight to strings keeping the initial and final pairs and
counts of **every ordered triple**. This fixes repeats, pairs and ABA.
A homogeneous second-order chain within each piece gives those strings
equal likelihood. Enumerate by consuming one triple at a time. Convolve
the piece histograms under independent draws conditional on the margins.
The upper tail includes ties.

The [initial plan](https://github.com/Nafarion/whales2human/blob/2984fde71b9317712163dfb7a8894f833709f64c/experiments/fourth-return/plan.md)
and [amendments](../../experiments/fourth-return/plan.md) distinguish
this test from [#1805](call-entropy.md), [ABA](../failed/return-after-switch.md)
and [pause timing](https://github.com/DenisSergeevitch/whales2human/pull/1735).
The test uses the fourth ending and full-piece margins retrospectively.
Reversal preserves the statistic. No inference of direction, receipt
or meaning follows.

## One view per date

[Denis’s review](https://github.com/DenisSergeevitch/whales2human/pull/1841#pullrequestreview-6471747927)
located the one movable piece independently and identified shared
calls. Of 3,161 valid S19A marks, 468 matched across tags that day
on count and all gaps within 2 ms. The screen may catch similar calls.
Choose the alphabetically first tag per date before eligibility.
Break at disputed wearer rows (109 in both views together, 53 on
selected tags). In May choose the first tag too and exclude disputed
sw140b_Coda_27 and sw143a_Coda_8 wherever present. Last tag is a
sensitivity only. Of 2,368 S19A marks in 145 blocks, 61 were invalid
or disputed and 142 in tails shorter than four. May had 228 in 12
retained sheets and 26 lost in tails.

| XYZX | windows | pieces | movable | observed | expected | possible | upper tail | power |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S19A first |1658|169|1|1|1.381|1–2|1|0|
| S19A last |1632|171|1|6|6.381|6–7|1|0|
| May first |148|18|2|3|2.250|1–3|.375|0|
| May last |228|22|2|5|5.375|4–7|.854|0|
| S62R dated |190|19|2|3|3.750|3–5|1|0|
| S62R undated |738|55|3|9|8.689|7–12|.567|.147|
| S05 birth |4793|288|25|96|94.940|75–119|.427|.598|

Power illustrates doubling the conditional weight for each additional
hit, at inclusive .05. A movable piece permits at least two counts.
Only March 2 2015 contributes variation in S19A. At sw061b, section
003 of sw061b00 starting at source row 1042, 520 legal strings have
no return and 320 have one. The observed piece has none. No date or
wearer ID omission yields five movable dates. With 12-call pieces no
development count can change. The screened wearer-only series has zero
movable pieces on 572 windows, the other role one on 697. Splitting
at overlaps leaves one on 711, trimming the final gap leaves one on
1,589. Count classes give seven vs 6.76 expected. Birth segment 277
at row 179 gave one vs 1.57. All 17 segments share one encounter.
The 13 dated remote files cover nine days, eight with windows.
The remaining 20 files have no inferred date or independence.

Originally all 23 development tags gave 6 vs 6.381 (2,219 windows,
248 pieces, one movable), both May dates 7 vs 7.125 (375 windows,
35 pieces, three movable). First tag without credit screening gave
1 vs 1.381 and 3 vs 2.25. Originally compressing runs gave 21 vs
20.75 across three movable development dates. The 9,999 original
control draws gave tails 1, .751, 1, .562 and .429 for development,
May, dated and undated remote and birth.

## A repeated middle

After seeing low support we tried XYYX, X different from Y. For
one symbol let P,T,Q count identical pairs, triples and quadruples.
Summing over runs shows **the number of runs of length two is
P − 2T + Q**. Each extra constant quartet implies an extra doublet
when pairs and triples stay fixed. The diagnostic in 6c8bc4f1c
compared XYYX at fixed triples. Then 1ab9a5cff specified fixing each
symbol's Q and the lengths of both edge runs. This fixes the number
of internal doublets per symbol. Conditioning on the whole run-length
multiset independently gives the same distribution. Given the skeleton
with lengths 1, 2 or 3+, permuting long lengths among each symbol's
internal long slots has constant multiplicity and cannot change XYYX.

| XYYX | observed | triple expectation | with runs | movable with runs | upper tail with runs |
|---|---:|---:|---:|---:|---:|
| S19A first screened |51|42.44|47.34|8|.0345|
| S19A last screened |53|45.93|49.73|11|.0763|
| May first screened |11|10.59|11|0|1|
| May last screened |10|9.90|10|0|1|
| Dated remote |10|7.57|8.58|2|.0833|
| Undated |46|40.19|45.58|14|.5104|
| Birth |317|290.30|312.63|72|.2263|

The original S19A result 78 vs 65.36 became 78 vs 73.81. Of those
78, 50 had role order ABBA or BAAB. First-view screened deviations
came from four dates (March 2, 19 and 26 2015 and May 13 2016).
Leaving out each known wearer ID gives excesses from 2.12 to 3.66.
But pieces of 12 give 43 vs 43, splitting at overlaps 11 vs 11.38,
separate roles 12 vs 12 and 8 vs 8.38. The small tail is unadjusted
after multiple post-score checks. Dropping one birth segment leaves
+2.58 to +5.56, one undated file −1.27 to +2.01.

### Keep the role schedule

Keep exact role slots and rotate each role's symbols independently
in each piece. This preserves circular within-role order but releases
the pooled triple constraint. Enumerate every offset pair including
identity.

| View | all XYYX vs expected | ABBA or BAAB slots | XYYX there vs expected |
|---|---:|---:|---:|
| S19A first |51 vs 58.06|155|34 vs 34.73|
| S19A last |53 vs 61.95|158|35 vs 35.85|
| May first |11 vs 7.58|13|6 vs 3.61|
| May last |10 vs 8.20|26|6 vs 4.21|

Removing S19A blocks with extra role labels gives 39 vs 41.80 and 35
vs 40.05. In May all-window upper tails are .106 and .285. The excess
does not survive this rival across panels. Circular boundaries are
artificial. Roles may pool callers. Annotation clocks do not exclude
echoes, overlap or sorting artifacts.

### Catalogue order only

Neither [Pacific](https://osf.io/download/2jhd4/) nor
[Mediterranean](https://osf.io/download/tnj3z/) identifiers guarantee
time order. Drop 36 partial dates in S02, keep prefixes and break at
224 ID gaps. S782M file 18 IDs 121–134 and 135–148 repeat the same
14 gap sequences. Exclude all 28, break at 67 ID gaps.

| Panel | windows | XYZX vs expected | movable | XYYX vs triple then run expectation |
|---|---:|---:|---:|---:|
| Pacific |20290|170 vs 164.27|80|623 vs 582.83 then 621.85|
| Mediterranean |3886|1 vs 1|0|64 vs 59.40 then 64.58|

Pacific XYZX upper tail .154 with .962 illustrative power. In groups
already increasing in input order, 85 vs 85.69. The XYYX residual
changes to −6.99. Omitting one clan gives −7.31 to +4.99. Omitting
Mediterranean file 22 leaves both hit counts unchanged.

**Next test.** Seek new timed encounters with localized voices. Audit
support without scoring observed returns. Require five movable dates
and an attainable tail at or below .05 before testing the cycle.

## Replay

Python 3.12, NumPy 2.3.5, xlrd 2.0.2, Bash and curl. At repo root:

```bash
set -eu
D=$(mktemp -d)
mkdir -p "$D/S04" "$D/Remote"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
tr -d '\r' < experiments/audio-caller-check-files.tsv |
while IFS=$'\t' read -r path id; do
  if [[ $path == S04/*.xls ]] && grep -Fq "  $path" experiments/inputs.sha256; then
    curl -fLsS --retry 2 "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" -o "$D/$path"
  fi
done
tr -d '\r' < experiments/remote-shortage-files.tsv |
while IFS=$'\t' read -r path id; do
  if [[ $path == Remote/*.xls ]]; then
    curl -fLsS --retry 2 "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" -o "$D/$path"
  fi
done
export OPENBLAS_NUM_THREADS=1
curl -fsSL --retry 2 'https://drive.usercontent.google.com/download?id=15y5Yt0IKtH9wzFNWkyzNdDUnhp-a62Kn&export=download&confirm=t' -o "$D/birth.csv"
curl -fsSL --retry 2 'https://osf.io/download/9hwmj/?version=2' -o "$D/pacific_coda_data.csv"
curl -fsSL --retry 2 'https://osf.io/download/hvj6k/' -o "$D/med.csv"
python3 -I experiments/fourth-return/run.py "$D"
python3 -I experiments/fourth-return/extra.py "$D"
python3 -I experiments/fourth-return/views.py "$D"
python3 -I experiments/fourth-return/check.py "$D" --catalogues
```

Use original links if endpoints change. All inputs are pinned.
[Credits and overlap](../../SOURCES.md) cover Gero and DSWP recordings
in Assayag et al. S19A, Sharma et al. S01 (same calls, section mapping),
Gubnitsky et al. S04, Project CETI, DSWP and Haifa S62R, Mevorach
et al. S120 dates via the published audit, Aluma et al. S05 and Hersh
et al. with Pacific, Balearic and Hellenic survey teams S02 and S782M.
Terms include unclear permissions, CC BY-NC-ND for the birth article
and CC BY-SA for S782M. Only aggregate analyses are shared.

Run prints original results. Extra gives post-score variants. Views
gives corrections (min first, max last, clean breaks at disputed
credits). Score columns after panel and variant are windows, pieces,
movable, minimum, maximum, expectation, hits, excess, movable dates,
positive dates, upper tail, mass at maximum, power, lower tail,
deletion limits among movable dates and log10 mass at maximum.
The initial Pacific any-end power diagnostic underflowed. Tilting
each piece before convolution fixes it. Use log mass for extreme
maxima. Day lines show the first seven statistics and remaining excess.
A separate Codex implementation rebuilt clocks, enumerated backwards
with integer weights and verified rotation means by products of
within-role frequencies. This checks arithmetic on the same recordings.
