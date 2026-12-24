# W03 · Does the second onset add information at 250 ms?

Exploratory audit of the published 19 pairs in [W03](../discoveries/paired-starts.md).
I have seen the table, joint labels, first gaps, lag analysis (#778), cutoff
checks (#221, #1019) and the failed broader [timing forecast](../theories/failed/inside-opening.md).
No held-out data or claim of prospective registration.

At 250 ms after A starts on the recorder, does B having started improve
classification of a joint split five over A having no second marked click
yet? Keep W03's retrospective A/B labels and eligibility. Use all 19 pairs
from 19, 26 and 31 March 2015 and 20 May 2018. Pool neither dates nor
microphones as independent trials. No training, new recordings or exclusions.
Stop if the table changes. A and B are local roles. No known listener.

Compare errors for A alone, B onset alone, both conditions together and
always predicting no joint switch. Count corrections and new errors by date.
A long opening is built into the label. It might explain apparent synchrony.
Require fewer errors than A alone and a same-date comparison where A is
still waiting and B's onset status differs, with a higher joint rate for B
already started. Without that contrast, extra information is unresolved.
Count possible joint-label placements among waiting rows before and after
fixing date totals. Check dropping each date and find every common deadline
where the combined rule is error-free. Do not select a new scoring deadline.

## Scoring details added for replay after the local analysis

The audit was run locally before submission. This section documents the
implementation. It changes no score. Use all rows of [paired-starts.csv](paired-starts.csv)
at [6d0c3f9](https://github.com/DenisSergeevitch/whales2human/blob/6d0c3f90566582f755696ef01762554cc5de6648/experiments/paired-starts.csv).
The input is the published selection, even where a later reconstruction
([#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258)) finds another eligible pair.

Use milliseconds on each recorder relative to A's first mark. No offsets,
rounding, external clock or new call selection. Set B1 = `lag_ms` and
A2 = `lag_ms - margin_ms`. At t = 250, count a mark at t as arrived.
Compare false, A2 > t, B1 ≤ t and their conjunction (B1 ≤ t < A2) against
`both_split == 1` for the two completed calls. Each mismatch costs one.
The first gap contributes to the outcome definition. The gap for a pending
click is reconstructed only to determine whether it has arrived by t.

Group by the supplied date, even across recordings. Among waiting rows,
count ways to assign k joint labels to n rows as n choose k, then multiply
the analogous counts for each date. Include empty groups as one arrangement.
For the deadline check intersect [B1, A2) across joint rows and remove
the union of these intervals for non-joint rows. Treat reversed intervals
as empty. This is a sensitivity check on the same labels.

## Follow-up · S01 with the prior rhythm requirement relaxed

This extension of [#1772](https://github.com/DenisSergeevitch/whales2human/pull/1772)
asks whether B helps on dates with both B states. The 19-pair check above
stays separate. This plan follows the local rebuild of the published
[#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258) totals and
precedes the new conditional count. Those totals, the date breakdown and
the original 19 outcomes are known. This is exploratory. The same S01
dialogues and dates have been used before. No new or held-out recordings.

### Recreate the broad sample

Use the pinned [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV
with the tag-to-date table from the [published replay](w03-part5-date-split-output.txt).
Follow [part 5](w03-part5-date-split.py), including its floating-point
seconds and stable file order on ties. Within each REC sort by TsTo. Take
adjacent starts A, B with different Whale labels, at least two clicks each
and lag at most 1.5 s. For each label require a previous call ending
(TsTo + Duration) by A's start and starting no more than 16 s before
that label's new start. Drop the requirement that both prior rhythms were
regular. The outcome is now two split fives, not necessarily a change.

In tag (REC prefix sw + digits + letter), REC, A start order, keep the first
view. Discard a pair if another tag on that date already contributed a
retained pair matching both calls in order, with equal click counts and
every corresponding interval differing by less than 3 ms. This retrospective
screen uses completed calls, so it cannot define an online forecast.
A split five has exactly five clicks, first two gaps each 200–320 ms,
last two each 100–200 ms (inclusive), and the sum of the first two is
at least 1.4 times the sum of the last two. Require both calls to qualify.
Reproduce 907 pairs, 40 removed and the four published near/far counts
before looking at the conditional rates.

### Test at the same 250 ms deadline

A is waiting if its first interval exceeds 0.250 s. B has started if
B's TsTo minus A's TsTo is at most 0.250 s. Use all retained rows,
counting an event at the deadline as arrived. No new fitting or retuning.

- Primary period (already scored): 1, 7 and 10 April 2015, 24 April and
  12 and 13 May 2016. Development: 16, 24 and 29 April 2014, 2, 19, 26
  and 31 March 2015. The 19-pair table overlaps these March dates.
  No S04 data enter this extension. All views on a date stay together.
- Within each date restrict to A waiting. Subtract the joint fraction
  with B pending from that with B started. Give each date with both groups
  equal weight. Report dates missing a group separately. Require at least
  two comparable primary dates, a positive mean and a positive mean after
  omitting any one comparable date. Otherwise the direction is unsupported.
- Separately count errors as above on all rows, including dates missing a
  group. Adding B only removes positive calls. Report false alarms avoided,
  joint outcomes lost and compare with always predicting no joint outcome.
  Report the same summaries for development and without 2 March 2015, which
  dominates its joint count. Show the cost on a specific missed case if any.
- Shared activity, repeated calls, uncertain roles and selection on future
  marks remain alternatives. Date sensitivity is descriptive. No claim
  about a listener, arrival path, identity or independent replication.
