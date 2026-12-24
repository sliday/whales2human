# Can we find both starts when their marks are hidden?

24 December 2026 · @Serouce with OpenAI Codex · exploratory audit of
reused recordings. First commit before measuring any opening recoveries,
candidate ranks or control scores.

[T-587](../../theories/current/pulse-partition.md) sorted **87 of 99**
overlapping pairs on the same May 2018 clips by pulse shape, given
all ten click times. If the sound helps **locate** both starts, adding
shape to level and rhythm should recover both withheld times, on the
right tracks, more often even on the remote recordings. The rival is
that most of the work is done by supplying the positions or by matching
levels and regular gaps. Clipping and the propagation path could mark
the tracks too.

[T-589](../../theories/failed/first-handoff.md) and
[#2633](https://github.com/DenisSergeevitch/whales2human/pull/2633)
supply the openings. [T-988](../../theories/current/may-arrival-order.md)
moves the marks locally. [#1531](../../theories/failed/pulse-swap.md)
searches mixtures for middle clicks between anchors.
[T-1647](../../theories/current/missing-codas.md) looks for entire
unmarked calls. We ask a narrower question about two **real overlaps**
and supply only two ordered groups of four times.

This is retrospective after both fifth clicks. No wearer, role, name,
time order of the two hidden clicks, worksheet row number, duration,
other marks or true number of missing clicks goes into the search. No
forecast that a listener will act. The same recorder times all clicks
within a case. No clock alignment, direct-path, emission order or
hearing assumption. The ten marks need not be two animals.

## Recordings and cases

Use the [27 S04 sheets](../inputs.sha256) and their [27 FLACs](../may-audio.sha256)
from [Gubnitsky et al.](../../SOURCES.md#s04-may-recordings), then all
[33 S62R pairs](../paired-opening.sha256) from [CETI, DSWP and the Haifa team](../../SOURCES.md#s62r-remote-codas).
Verify the relevant paths in each manifest by SHA-256. Use signed 16-bit
PCM, 60 kHz for May and 96 kHz for Remote. First channel throughout.
A decoded May WAV must match its FLAC's STREAMINFO count and PCM MD5.
Repeat CETI22-027 on channel two as a paired sensitivity, never as
more cases. No manual scoring or publishing source material.

* Keep sw140a and sw140b together on 20 May 2018, sw143a on 23 May.
  As in T-587 omit the non-launch second views 140b 19, 21, 26.
  [T-749](../../theories/current/two-tag-labels.md) documents which
  recordings overlap. Treat one May file as a deletion group.
  Use both May dates for one diagnostic threshold
  only. Apply it unchanged to Remote. No fit for the primary comparison.
* Treat Remote as one transfer panel. Group conservatively by year
  (CETI22-027 and all CETI23). Report documented dates separately
  using [T-1056's mapping](../remote-shortage-checks.md) and leave
  all unknown 2023 dates in one bin. CETI22-027 is 9 July 2022.
  CETI23 numbers 070, 086, 104, 109, 116, 157, 184, 192, 205, 221,
  225 and 232 are 1, 2, 3, 4, 4, 7, 10, 10, 13, 13, 13 and 15
  March 2023 respectively. Do not infer a date from a nearby
  number. Merge recording-number suffixes for deletion checks.
  Repeated individuals cannot be ruled out across years.
* All data are spent. T-587 counts and misses, the imbalance across May
  dates, the level result in #2633, prior annotation audits and the
  reader schemas were known. A pre-score inventory counts eligible
  rows, overlaps, repeated prefixes and edge coverage only. On Remote
  the inventory found 1,184 rows with ≥2 marks, 1,018 with ≥5, 71
  repeated prefixes within files and 124 usable pairs in 20 files.
  No sound scores seen and no undated recordings claimed as fresh.

1. Take the first sheet, physical row numbers starting at 1. In May
   start at row 2, column E. In Remote start at row 1, column A.
   Read numeric nonempty times in column order and keep the first five
   if ≥5. Round seconds times sample rate to nearest integer, ties even.
   Require strictly increasing marks. Collapse identical first five
   mark times within a file to the earliest row. Flag both rows if four
   consecutive opening gaps agree to within 2 ms each in another file
   on the same May day or in the same Remote year.
2. In each file take all unordered pairs with strict overlap of the
   first-to-fifth intervals. Sort by earlier first mark then ascending
   worksheet row numbers. Reject flagged pairs, then any two of ten
   marks closer than 6 ms, then reuse of an already accepted row. This
   follows [T-587](../pulse-partition-plan.md). Require its 99 May
   pairs (112 overlaps, 6 close, 7 reused). Keep count of file edges
   or unusable samples as misses, never select a substitute.
3. Within each case run **two separate searches** on the unmodified
   audio. Supply marks 2–5 from each train in the hidden test, marks
   1–4 in the control. Sort the two supplied tracks lexicographically by
   those four times. Never compare the two inputs to infer the answer.
   The control has no earlier member of those annotated rows. An extra
   pick there need not be silence or a spurious animal click.

## Fixed search

All windows are inclusive. Durations in milliseconds below are integer
sample counts at both rates. Work in samples from file start with no
offset or filtering delay. A search fails if the earliest supplied
time lacks 602 ms of history or the last lacks 4 ms of following data.

* At sample n let height be the absolute deviation from the local
  mean over n ±2 ms. Multiply by that window's length to evaluate in
  integers. For each visible mark choose the tallest sample within
  ±2 ms, earliest on ties. Take its height and the raw samples within
  ±1 ms. Subtract the snippet mean and divide by Euclidean norm.
  Fail on a zero height, zero norm or reused visible centre.
* Independently for each track search 25–600 ms before its first
  **visible** mark. The broad interval admits both fast and long first
  gaps. Never drop a pair for its hidden gap. Exclude samples strictly
  within 6 ms of any of the eight visible marks. Repeatedly take the
  tallest positive remaining sample (earliest on ties) and suppress
  all samples strictly within 6 ms of it. Stop at 24 picks or exhaustion.
  The cap allows about 42 candidates per second in these dense scenes.
  Normalize snippets as above. Discard zero norms without replacement.
  Require the two proposed peaks to be at least 6 ms apart.
* For candidate p on a track use three scores. T is the smaller divided
  by the larger of its gap to the first supplied mark and the median
  of the three supplied gaps. L uses the same ratio for its height and
  the median of the four visible heights. S is mean similarity to its
  four visible snippets. Similarity is the maximum absolute dot product
  over ±0.25 ms shifts, zero padding without renormalizing. See
  [T-587's score](../pulse_partition.py). X uses the other track's
  snippets instead. All scores run from 0 to 1.
* Maximize the sum over a permitted pair of peaks. Compare T, L, B =
  (T+L)/2, S alone, **H = (B+S)/2** and the wrong-track control
  W = (B+X)/2. Thus shape and the combined baseline have equal weight.
  Round each per-track score to nine decimals (nearest, ties even),
  compare sums as integers in billionths. A tied best pair or no
  permitted choice is an abstention and scores a miss. Confidence
  for a unique answer is the lower of its two rounded scores. Compare
  raw sample indices to the omitted marks rounded as in selection.

## Decision before scoring

One trial per retained overlap. Success requires **both** guesses
within 2 ms inclusive of their own omitted first marks. The exclusion
of separations <6 ms makes order unambiguous on a hit under that
tolerance. Report whether the correct two candidates were available,
switched hits, one-mark hits, misses, abstentions and per-case locators.
Also compare H's order alone with simply using the earlier of the two
second marks, giving abstentions no credit.

Require ≥50 trials and ≥5 files per panel, else unresolved. Predict
H recovers ≥50% of pairs on each panel, gains ≥10 percentage points
on the strongest overall of T, L and B **in each panel**, and beats
W there. Require a positive gain over that strongest baseline after
each single file-group deletion (reselect the best baseline). Otherwise
retire this joint prediction here. One extra complete recovery per
ten is the target, since a correct choice on only one side cannot
settle order. Show paired gains and losses, file-group deletion range,
date or year counts, dropping sw140b, and a stress test excluding any
pair reaching 0.999 of full scale in ±3 ms around a marked click.
These are finite-case contrasts. No independent trial p values.

**Separate check for inventing starts.** For H and B separately use
all May controls, assigning abstentions confidence −1. Sort descending,
take the value at zero-based index floor(N/10) and issue only unique
answers strictly above it. Thus at most 10% of May controls can issue.
On Remote report control issues, hidden issues, exact recoveries among
issues and out of all pairs. Check whether ≤10% controls issue and
≥50% hidden pairs are recovered together. The diagnostic cannot rescue
the primary verdict. Similar sound before a marked start could be a
previous call, an echo or an annotation error.

Run `python3 -I experiments/hidden-opening-pairs/run.py "$D" --details`
and `python3 -I experiments/hidden-opening-pairs/check.py "$D"` from
the root. Check selection, peaks and winning decisions with a second
calculation. Test synthetic locations, ties and masking before scoring.
