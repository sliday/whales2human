# T01 · Which labels go missing during a descent?

@Nafarion with OpenAI Codex, 2026-12-23. **Exploratory reconstruction**.
Before this branch we had run the entire local analysis below, including
the coverage probes. We know 4 vs 166 wearer and 0 vs 160 other marks,
117 matched pairs and no matched pairs under file bracketing.
There is no untouched split. The final section is an additional stress
test specified before computing it.

Closest is [AnvarBakiyev's comparison](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7976901937)
on the same Dominica days (2014-04-29 and 2015-03-19, 03-31, 04-01).
To separate loss of *other* listings from loss of the whole annotated
exchange, check wearer labels on the same recorder in the same seconds.
[#877](../../theories/current/depth-credit.md) motivates checking the
vertical gap. [Listing share](../listing-share/measure.py) starts
from a known listing on B. Here we also include time without a listing
on either tag. No hearing, identity or departure forecast. B is another
tag, not an identified caller or recipient. Duplicates across instruments,
joint annotation effort, sound paths and group activity are alternatives.

## Local protocol and later local checks, preserved in order
## Clock and sample

S01 dialogues.csv (#297 wearer=Whale 1, every other label other),
S06 PRH files, 119ab, 078abc, 090ab, 091ab, fixed four days.
Use listing-share/measure.py clocks(codas,4) on S01, gaps padded
with zero. Validate forward/reverse offsets, compare S19A clocks.
Restrict all tags to first through last >20m raw depth on each.
Motion state as companion_links.py: raw 10 Hz pressure with initial
sample replaced by second, trailing five-sample median. At integer
seconds on A use nearest index 10*t and same for B after transferring
clocks. Require observations from i-64 to i on the worn interval.
D if (p[i-10]−p[i-60])/5 >=.5 m/s and mean pitch [i-50,i) < or
equal −20 degrees. L if absolute speed <.3 and absolute pitch <20.
Use nanmean pitch. Use trailing median depth at i also for depth
boundaries. A is in D and 2<= depth <200 m. Label that second J
if any other worn tag is D (any depth), otherwise S if at least one
other is L with depth <30 m including at surface. Else unused.
No double count of A seconds when two others qualify. Count solo
and joint in the same descent separately. Use half-open seconds
[t,t+1) for marks. Include fractional onsets on each recorder once.
Group qualifying A descents by consecutive D seconds at 2–200 m,
break on gaps >30 s or a return above 2m (depth <2 between D seconds).
That is a measurement unit only. Count distinct A descent exposures,
seconds, wearer and other counts, any, wearer and other occupancy.
Record joint exposure with both tags at similar depth (|gap|<=8.7m).
Sensitivity with S19A marks and its clocks, all other roles, removal
of 078b, time transfer +/-1s, central ±60 s around #488 boundaries
removed plus stops per recount_quiet.py, and excluding moments where
a third tag is worn. Check own vs other assignments when duplicated
as wearer across tags. Retain all records in main S01 for comparability.

## Balance before counting calls

Slice into non-overlapping ten second blocks on A, absolute tag
grid. Require 10 seconds in exactly one state and a single descent.
Within A match each S block to one J block without replacement,
same 25m band of mean depth, same first vs subsequent 60s of descent
(midpoint of [i,i+10), i+5, first if i+5 minus first D is strictly below 60). Maximize count then minimize absolute time distance,
then absolute difference in depth. Use linear_sum_assignment within
cells on |integer clock difference| + |depth difference|/100000.
Stable index sorting as scipy. Show numbers of blocks and unique
descents by tag before joining labels. Report gain in share of
blocks with any, wearer, and other marks (J−S), and difference
between latter two. Context indicator at least one mark of any role
on A in [descent first D−120, first D) when entire interval worn.
Show these strata without selection on later marks.

Sensitivity use all qualifying seconds and all blocks. Show date
omissions and removal of each A, plus paired sign exchanges by date
(whole date, all 2^days). Multiple tags can hear the same event.
To test a timing alignment diagnostic, circularly shift both marker
types jointly on each A's worn interval by a random integer 120 to
600 seconds either way in 999 draws, seed 1062, compare with observed
on fixed matched blocks. This destroys depth associations too, not
a null of no communication. No animal-level inference. A putative
other-specific drop would need stable own marks, greater other than
own changes on every date, at least 10 distinct matched descents per
condition on >=5 dates (already impossible), and survive deletions
and time shifts. An own drop weakens specificity. The denominators
and both nulls remain descriptive for four dates.

### Local decisions

03:17 UTC before own/other scoring. Independent exposure counts match
2068 s solo in 21 descents and 4911 s joint in 48, of which 2162 s
at <=8.7m depth difference. Same at 1 Hz on both clocks. 117 pairs
of blocks, 13 vs 20 distinct tag-descents, 4130 s median time
difference, 4.60m median absolute gap. In the incident report 35 vs
81 min; ours 34.47 vs 81.85 min. No tuning to recover rounded times.
Check S01 and S19A independently. For wearer disputes remove both
wearer labels across tags on the same date with matching gap patterns
(<2ms each, identical click count), no restriction by timing (as in
#1853). Joint close indicator refers to at least one descending
other tag within 8.7m. Context strata are per block (not rematched).
Shifts by complete seconds on integer grid from ceil(first worn)
through floor(last worn), carrying marks together. Sign exchange
reference inclusive, two-sided by absolute contrast. No silent
seconds outside the observed wear intervals imputed.

03:18 UTC, post-score. #877 shows shared annotations only when depth
difference <=8.7m and many dives outside listing spans. No full coverage
map here. Do not treat the whole pressure record as annotated. Compare
where the result rests using nested *proxies*, not denominators for
true detection. Keep matched pairs when (i) both A intervals are
between A's first and last listed onset, (ii) both A intervals have
at least one mark before and after the entire A descent in the same
REC file stem (first 9 characters), (iii) equivalent bracketing anywhere
on A and on a worn B across that descent, without same-file requirement.
Exclude evidence between first and last qualifying A second, padding
both ends by 30 s, for (ii) and (iii). Re-match 10s blocks within
these pools too, *without* using current labels for (ii) and (iii).
Spans can select on the outcome and do not rule out missing files.
Check when the observed difference is driven by simultaneous proximity
in depth: both A intervals must have the same close/far status (majority
of 10 seconds, closest qualifying B, tie close, threshold 8.7m per
#877). Use this as an overlap diagnostic, not a correction. Deduplicate
A perspectives by picking the one recorder per day with the most matched
blocks in the original blind exposure audit, ties alphabetical. Inspect
sensitivity to all other single-view combinations. Report matched occupied
blocks and descent count after removing disputed wearer labels.

Reconcile counts against #1062 with instantaneous states re-evaluated at
the exact time of each onset, 10 Hz nearest index, retaining plan wear bounds
and filters. No threshold tuning. If still different, show boundary
sensitivity without claiming that either version is definitive.

## Operational details for replay

Use REC characters 3–6 (S19A Tag where present), TsTo in seconds.
Sort within tag by onset, duration, size, gaps ICI1–40, wearer flag,
then input order. For each ordered pair of tags on a day, list all
A minus B onset differences for equal sizes with every absolute gap
difference <.002 s. Take the first difference with most neighbours
strictly within .5 s including itself, median in that window if at
least four. Fill the missing 078ab link by adding the two via c.
Read B at A minus that offset (round 10 Hz indices to nearest, ties
even). See [clock implementation](../listing-share/measure.py#L47).
Use p in metres, pitch in radians converted to degrees, index zero
at time zero. The five-sample filter is on pressure. Group D seconds
using A alone before asking what B does. S and J are mutually exclusive
per second. The last included second is floor(last worn), even if
partly observed. Each onset qualifies once per recorder.

The [break screen](../recount_quiet.py) here removes times within
60 s inclusive of 16346 on 078c and 6432 on 091a and stops strictly
before 33470 on 119a, 31620 on 119b and 32485 on 090b, local seconds.
Run each sensitivity separately. In the paired analysis require
exactly one other tag in bounds. Signs apply to sums of J minus S
block occupancies. Shifts use NumPy default_rng, sorted tags, sample
magnitudes then signs per tag. File and both-tag bracketing mean
strictly before start minus 30 and after last D second plus 31,
with B's wear spanning those padded bounds in the two-tag check.
A's file proxy is REC[:9] only. Span alone requires a first mark
at or before block start and a last at or after start plus ten.
Report existing pairs retained and the new optimum on eligible blocks.
Check ambiguous labels after matching, leaving clocks and proxies fixed.

## New falsification checks

Use S01. Intersect the original proxy interval with S1639B on_whale_s
inclusive to off_whale_s exclusive (10 Hz, last index off*10−1),
retaining the 64-sample history rule. Recompute blocks and pairs.
Repeat with the ambiguity screen. Report step counts >5 m in 0.1 s
on the intersected interval. Drop entire tags with any such step as
a diagnostic if present. Also repeat with a trailing 5 **second**
median on raw depth for the >20 m bounds only (complete windows,
first sample replaced), intersected with S1639B.

For each A remove its clock anchors from every descent entering
its new matched pairs, both conditions, from first D minus 30 through
last D plus 31 inclusive. Leave all other instruments unchanged.
Refit clocks by the same method, require links to every original B,
otherwise abstain for this A. Report original pairs supported with both
ten-second labels unchanged under refit. Show link losses. A clock
borrowed from other calls is still retrospective.

On the intersected original-filter pairs, greedily keep the pair
nearest in time first (then smallest depth gap, A, S time, J time),
discard within-descent matches and never reuse an A descent in
either condition. Report each date, any, wearer and other occupancy,
and exact absolute date sign tails as above. Repeat requiring marks
bracketing both descents on A with the 30 s padding defined above.
This sacrifices power to test repeated-block dependence. A reversal
or collapse weakens even the general listing contrast. No variant
can pass the five-date criterion or establish an acoustic absence.

08:38 UTC, before running the extra checks. [#1927](https://github.com/DenisSergeevitch/whales2human/pull/1927)
flags startup spikes and a 078b glitch. In a separate pass mask
the first two seconds of all tags and seconds [3524,3528) of
078b when computing the >20 m limits. Exclude the affected samples
and 64 subsequent samples from motion states, on both A and B.
For the whole-tag deletion check, omit any links to removed tags,
and omit A if it has no surviving B. Use the original clock links
except for the separate refit check. A clock refit removes annotations
on A only. Calculate last D on the grouped second grid with history.

08:40 UTC after nearest-only result (1 occupied J, 0 S in 12
pairs). That rule can pick one edge of a descent. Keep the 12
selected pairs of descents fixed, average the eligible original
matched blocks joining each ordered pair uniformly. Report the
distribution of total occupied J blocks by convolution of these
twelve Bernoulli distributions, the chance of one or fewer and
the expected occupied count on each side. These are design
weights, not probability of the hypothesis. Use exact midpoint
of the two central values in the 50-sample check and compare
the initial upper-middle implementation.

## 2026-12-23 Post-score amendment and review checks

At 08:43 UTC [e7f84fba](https://github.com/Nafarion/whales2human/commit/e7f84fba235cb3ca6dd6d6cd49c2945336bcfe87)
expanded “block midpoint” in place **after** scoring. This dated
note records that edit retrospectively. The [prior text](https://github.com/Nafarion/whales2human/blob/dcb049e4053bf7bffec83495b64b4708ae62869c/experiments/who-is-missing/plan.md)
did not resolve two conventions. The main code used i+5 for the
half-open ten seconds. Using i+4.5 (mean of integer sample times)
with the same strict <60 rule changes eight pairings. Both give
117 pairs and zero occupied S. J wearer / other / either counts
are 20 / 18 / 28 at +5 and 19 / 18 / 27 at +4.5. The nearest check
gives one occupied J in 12 either way. Under uniform draws the
respective expectations are 4/3 and 71/60 and the probabilities
of at most one are 7/12 and 199/300.

At 10:38 UTC after reading the independent recount by @siriusfreak
with Claude Opus 5.5 on [#2021](https://github.com/DenisSergeevitch/whales2human/pull/2021)
and checking those results. [Review script](review.py) uses S01,
the original clock and the +5 convention except where stated.

* On recorder A, group all onsets by the first nine characters of
  REC (file stem before the underscore). Use closed spans from
  first to last onset per stem. Count integer samples t in any
  span once. Require both endpoints i and i+10 of a block in one
  span. Count each side separately. Require the two blocks each
  to qualify, allowing different stems, then rematch the qualifying
  blocks with the original rule. This adds no descent padding.
  Spans depend on the outcome and cannot certify coverage.
* Count unique triples (A, S descent start, J descent start)
  within date, and occupied other blocks per J descent. Repeat
  the main and nearest summaries without March 31. Check for
  090c in the full S01 and S19A tag columns before tag filtering
  and report the S1639B wear limits. Do not infer a clock for it.
* Replace only the first 090b pressure sample with the second
  before finding the first value over 20 m. The movement filter
  already did this. Keep all other wear limits and links fixed.
  Rebuild the grid and matches, repeat the nearest check and
  uniform block draws above using exact fractions.

These are descriptive diagnostics on the same dates. The independent
review prompted them and already supplied many of the numbers.
