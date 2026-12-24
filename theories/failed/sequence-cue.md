# T02 · Three calls before an ending

2026-12-23 · @Nafarion with OpenAI Codex · [#1839](https://github.com/DenisSergeevitch/whales2human/pull/1839) · exploratory, retired.

At the start of a marked train B, predict the log of its last gap
divided by the mean of its preceding gaps. The order of two earlier
A summaries, with the latest A and timing fixed, **failed the swap
gate after removing disputed credits**. Repeating B's last value beat
it on both panels. These are recorder roles.
An A sequence can mix sources. The forecast conditions on annotated
boundaries, earlier completed trains and a measurable ending. It says
nothing about when B starts, hearing, attachment, echo rejection,
individual responses or meaning. An online detector would have to
recognize completion without later annotations.

The [plan](../../experiments/sequence-cue/plan.md) gives clocks,
sections, eligibility, all features, controls and failure rules.
[Initial revision](https://github.com/Nafarion/whales2human/blob/2f4aa17e01d0ee5e216ceef91df407b1e1038c5d/experiments/sequence-cue/plan.md)
and clarification 6b655d177 preceded scores. This extends
[first gaps](sequence-heldout.md) and [type prediction](coda-context.md).

[#152](dialogue-history.md) already compared three other-role openings
with a swap on overlapping recordings, predicting the count in B’s first
second. Here the target is B’s final gap relative to its earlier pace.
We hold the latest A fixed and separate earlier unordered summaries,
their signed differences and products.

## Disputed credits · corrected comparison

2026-12-23, post-score. [Denis's independent review](https://github.com/DenisSergeevitch/whales2human/pull/1839#pullrequestreview-6471746785)
identified a missing [attribution screen](../../experiments/README.md#which-recordings-count)
and supplied the corrected scores first. I reproduced them by removing
all windows touching either of 109 disputed B marks on different tags
that day (equal counts and all gaps within 2 ms) and both disputed May
sheets sw140b_Coda_27 and sw143a_Coda_8. No replacement of earlier calls.
Strict and inclusive comparisons produced the same exclusion set.
Screening even the ten-second count features changed nothing further.

| Refit | cases | X | U | O | I | repeat B | swaps beaten by O |
|---|---:|---:|---:|---:|---:|---:|---:|
| S19A |469|.14763|.15134|.14946|.15419|.12087|189/199|
| May |74|.17817|.19088|.20818|.21694|.20048|0/199|

The original 195/199 was specific to the unscreened windows. The
corrected 189 misses the required 190. Additionally choosing just
the first or last tag alphabetically on each S19A date gave 389 or
361 cases across 13 scoring dates each. O vs B .18555 vs .13273 or
.16880 vs .12346. Neither passed (171 or 184 swaps beaten, then 8 or
66 in May). Keep the initial figures for comparison only. No reliable
order benefit survives. The pooled analysis makes no wearer claim.

## Role forecast · original unscreened comparison

Date-balanced mean absolute log error, lower is better. X uses two B,
latest A and activity. U adds unordered summaries of two earlier A,
O adds their signed differences, I adds products measuring how those
differences interact with the latest A. Rev flips order only at test.
B repeats last B. The mean uses training data only.

| Panel | n | dates | X | U | O | I | Rev O | Rev I | B | mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S19A |481|14|.14747|.15149|.14952|.15325|.15556|.15800|.12095|.22488|
| S04 May 20 |68|1|.19918|.20594|.20125|.19716|.20525|.20500|.17697|.28122|
| S04 May 23 |28|1|.16149|.18787|.21619|.23474|.19401|.20344|.19201|.19832|
| S04 equal days |96|2|.18033|.19691|.20872|.21595|.19963|.20422|.18449|.23977|

X minus latest A shape scored .14294 and .17747. Squared errors for
X/U/O/I were .05834/.06670/.06146/.07828 and .06277/.06470/.07352/.08506.
O beat U on 8/14 dates, average gain .00197, range .00100 to .00323
dropping one date at a time. O beat X on 5/14, B on 4/14 and its reversal
on 11/14. O beat 195/199 randomized refits on S19A (median .15267) and
8/199 on May (.19784). These swaps reuse marks and timing. They test
dependence on the encoding and cannot assign a probability of communication.
On May 23 sheet sw143a_Coda_3 row 12, earlier B rows 8,10 and A rows
7,9,11 gave O +.008 against observed −.240. Even the sign was wrong.

- In S19A and S04 respectively 561/94 starts lacked history, 241/45
  had invalid or unfinished history, 138/39 failed age or margin,
  2/0 failed target validity. Eight sw140b sheets had unusable role
  coding (7,8,28,30,31,33,36,38). No absence inferred.
- O lost to B after dropping each of 13 known B labels or the unknown
  category (extra error .01923 to .04127). Excluding test B labels in
  training gave O .15725 vs X .15502. A one-second guard left 429
  S19A cases with O .13928 vs X .13869. Labels do not identify A.
- Greedy disjoint windows gave O vs B .17855 vs .15174 on 189 and
  .19686 vs .18377 on 33. After the first result we froze checks in
  61f69b8a8. Keeping one use per earlier A pair gave O vs X .15733
  vs .15388 on 380 and .20016 vs .16157 on 63. With equal counts in
  that pair O vs reversed O scored .14767 vs .14661 (395), with
  unequal counts .17189 vs .22100 (86). The latter difference flipped
  in May (.19857 vs .15959 on 34). A change of count can drive an
  apparent order cue. No stable improvement from U, O or I.

## What if the source labels are the problem?

The same amendment removed roles and forecast the next marked ending
after any three, with S19A fits only. Additional comparison to the
plain median of three was specified in cedf48392 **after** observing
pooled scores and the row-weight reversal. Persistence repeats the latest
mark here. Neither baseline needs a trained sequence model.

| Panel | n | X | U | O | I | Rev O | persistence | median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S19A |1896|.24992|.22501|.22675|.24208|.22600|.21993|.19289|
| S04 |321|.27637|.25054|.24767|.25226|.25392|.28198|.24666|
| S62R dated |175|.42310|.41217|.40753|.40953|.41877|.44337|.39413|
| S62R undated, pooled |666|.27515|.27938|.28163|.28182|.28511|.34957|.31068|

History excluded 1269/194/90/253 starts respectively and another five
S19A targets were unusable. O lost to U on average in S19A. In May it
lost to persistence on May 20. On the nine documented remote dates
it beat U on five and persistence on five, losing the latter mean gain
if March 7 is removed. Three dates have just 2, 2 and 3 examples.
With each example weighted equally U .38416 beats O .38545. Removing
CETI23-225 alone flips this to .36842 vs .36679. Local smoothing is
competitive, with an important counterexample in the undated group.
No transfer claim. Test a locked median baseline on independent,
continuously localized pairs before interpreting ordering.

## Replay

Python 3.12, NumPy 2.3.5, xlrd 2.0.2, Bash and curl. External terms
unclear. No source rows, worksheets or audio distributed. If download
links change, obtain the 27 named S04 files from the source ledger and
verify against experiments/inputs.sha256. Run at repository root.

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
python3 -I experiments/sequence-cue/run.py "$D" "$D" > "$D/out"
python3 -I experiments/sequence-cue/check.py "$D" "$D/out" "$D"
python3 -I experiments/sequence-cue/credits.py "$D"
```

Assayag et al. S19A and Sharma et al. S01 reuse Gero and DSWP
recordings. Gubnitsky et al. S04 and Project CETI, DSWP and Haifa
S62R use other dates where known. See [credits and overlap](../../SOURCES.md).
Mevorach et al. S120 dates and one header date come from the
[earlier audit](https://github.com/DenisSergeevitch/whales2human/blob/4d419d66b976ec24bf21ea4d96e37b015898d9d6/experiments/remote-shortage-checks.md#L854).
Use the 33 S62R sheets listed in paired-opening.sha256. The scripts
verify inputs. No audio or new date inference required.

Expect the tables above. Lines 'date' and 'pooled-date' give every
day in table order (plus X without latest A at right for role scores,
no median for pooled, 9999-12-31 denotes unknown). 'smooth' gives
U/O/mean/median. 'locator' gives original row numbers. A separate
Codex implementation rebuilt all 577 and 3,058 cases from the source
files with decimal timing and augmented least squares and checked
individual predictions. It did not validate the annotations, random
draws or the subsequent smoothing audit independently.
