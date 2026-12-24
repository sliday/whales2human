# Can four clicks mark sex and help predict another whale's fourth click?

@Waland2 with OpenAI Codex · 21 December 2026 · exploratory

Whales might coordinate more closely within sex. Test whether relative
timing in a single opening identifies the caller's sex in a different
family. At the third click of a second whale B, follow A's timing only
if A's opening resembles the template for B's sex. Expect a smaller
fourth-click timing error. B may simply keep its own beat or share a coda
type with A. Age, identity or family could explain any sex distinction.

I read [T02](../theories/current/shared-rhythm.md), [T-88](../theories/failed/third-click.md),
[#486](https://github.com/DenisSergeevitch/whales2human/pull/486),
[#535](https://github.com/DenisSergeevitch/whales2human/pull/535)
and [#605](https://github.com/DenisSergeevitch/whales2human/pull/605).
I saw their examples and results including five-click ranks, weak
2010 audio support, the field roster, headers and counts by ID, date and
file. No scores for this rule yet. Reused observations, no blind
replication. Codex chose the question and will implement and recount it.

## A template learned in 2005

Use [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas keys
1–4930. Roster from [Gero](../SOURCES.md#s27g-gero-thesis) pp. 24,
27, 44 and 79–84, [Konrad](https://dal.scholaris.ca/handle/10222/73515)
pp. 58 and 70, and [#196](https://github.com/DenisSergeevitch/whales2human/pull/196).
F adult females 5130, 5560, 5561, 5563, 5722 and young males 5703,
5727. U adult females 5151, 5562, young female 6058 and young male
6035. Keep calf and juvenile together. Exclude pooled and unknown IDs.
Remove both credits for different roster IDs on one date with the same
count ≥4 and all gaps within 2 ms. Take the first three gaps, each
≥15 ms, independent of final length or type.

1. Train only on F in 2005. Divide three gaps by their sum. Average
   vectors within each whale then equally over whales per sex. Label
   by nearer Euclidean centroid, ties female. Compare the same rule
   using the span alone. Score U, then later F separately (repeat
   animals). Average correct fractions per whale within sex then over
   the two sexes. Show within-recording and young-only comparisons,
   each date deletion and all training and U sex allocations retaining
   male counts per family. Repeat holding stage fixed.
2. With all four U whales and ≥5 openings each, balanced accuracy ≤.50
   retires this marker, ≥.70 beating span with an inclusive reallocation
   tail ≤.05 and positive skill after each scorable date deletion is a
   candidate. Otherwise inconclusive. One young male versus one young
   female cannot isolate sex. No general sex inference without several
   stage-matched contrasts across units.

## Predict the next click, even if the marker fails

Use 2010 F and U fragments (keys 2, 3, 9 of the
[#486 index](https://github.com/yes-i-like-pina-coladas/whales2human/blob/db6f6ccd6aca41b9cab3af1b58c680afaa74e66e/experiments/borrow-links.csv)).
Check recordings and intervals with [S82R](../SOURCES.md#s82r-recording-identifiers)
and fragment clocks and peaks with [S07](../SOURCES.md#s07-wham-clips).
Then separately test the unchanged forecast on the six S01 development
dates with a known recipient in [S196T](../SOURCES.md#s196t-tag-inventory).
Use 114b, 119b, 061b, 078c, 085a, 090a respectively. Tweak (078c) is
male, all others female. Use one view per date. Require wearer B and
nonwearer A in one REC, check [S19A](../SOURCES.md#s19a-retagged-deployment)
focal flags and ID, apply W02's 30 s release buffer and reject disputed
wearers across same-day tags. Also check marker accuracy on the selected
wearers. A's sex is unknown here. Keep these checks separate. No F04 dates.

* Use the immediately preceding start A within 2 s of B in one fragment
  or REC. Different assigned sources, no onset ties. A4 must arrive
  ≥100 ms before B3. Require B's first two gaps ≥15 ms. Reject competing
  marks within 2 ms of the seven input clicks using marks through B3.
  Count anonymous starts as blockers. One forecast per B3, conditional
  on assignment and a marked B4. Count missing outcomes separately.
* H is median gap three of the 15 nearest 2005 openings by summed
  absolute differences from B's first two gaps (ties by key). If B has
  a previous fourth click before A1 within the same fragment or REC
  and its start is within 30 s before A1, put 25% weight on that most
  recent third gap and 75% on the median. Use only clean openings.
* Scale A's third gap by the ratio of B's to A's first-to-third
  span to give C. Predict H + .25(C − H) if A's predicted sex matches
  B, otherwise H. Compare H, always update, opposite gate, span gate,
  repeat B's last gap, and where known, gate on actual sex or stage.
  No later clicks, eventual duration or learned test-day parameters as
  predictors. Assignment and clip linkage are retrospective, using
  eventual length. No inference from missing calls.
* Mean absolute miss in ms within date then equal dates. With ≥20
  cases over ≥2 dates and both gate states present, nonpositive gain
  against H or always retires the forecast in that panel. A candidate
  needs ≥2 ms saved over both, superiority to opposite, span and repeat,
  gains after each date deletion and upper tail ≤.05 for saving over H
  rotating whole A cues within date and caller (local role on tags),
  ordered by fragment or REC then onset, 9,999 draws, seed 682, add one.
  Otherwise inconclusive. Report counts, misses, omissions by recipient,
  competition at B4, A4 ≥100 ms before B1, and the best weight in [0,1]
  in hindsight. Check how often the gate agrees with actual sex.
* Freeze implementation before U and 2010, then before tags. Run
  `python3 -I experiments/rhythm_sex.py "$D" --details` for training,
  add `--historical`, then `--tags`. Pin S01 7228c8e, S82R 3c0fe9d,
  S07 a2e5d6d, S19A aab40e2 and the index db6f6cc. Recount from
  source rows separately. Travel time, echoes, motion, earlier decisions
  and shared activity remain unknown. Seek new localized encounters
  with age-matched individuals of both sexes before inferring a response.

## T-776 · Fit before later scores

[First plan](https://github.com/Waland2/whales2human/commit/73acc49391ee1d3c6f8e356127238a22ee5d7e20).
After excluding 780 and 799, 346 of 354 assigned openings qualified
on 14 training dates. In-sample balanced accuracy .692400 vs .564445
using span. The two males split sharply (53/53 vs 7/39 correct).
Add a diagnostic omitting each training whale from both centroids
in turn, leaving H and the primary rule fixed. Check how many decisions
change. Compute the shared-recording comparisons from S82R in the recount.
Use integer nanoseconds. Check conflicting credits retrospectively.
Filter the previous B opening for competing marks through A1. Count
competition at the target separately, never filter on it in the primary.
Rotate across numeric groups within date and caller for historical clips,
lexical REC on tags. Reconstruct the S07 clock from exact common samples.
Use the [#535](https://github.com/DenisSergeevitch/whales2human/pull/535)
first-difference peak diagnostic at 500 ms plus cumulative gaps on
channel one (±2 ms, above ≥19 of 20 controls displaced ±15…150 ms in
15 ms steps, and above three times their median). No threshold changes.

## After 2010, before tags

[Historical freeze](https://github.com/Waland2/whales2human/commit/4e6b14eb21d777678a1e3def3216501ba8497f81).
U .392384 vs span .354637, later F .567626 vs .472331. In 40 historical
turns the rule missed by 16.064143 ms vs 12.732143 for H and 16.221262
always. Both predictions fail their own comparisons. Keep them unchanged.
Check whether even perfect choice between H and the quarter update on
each trial could save 2 ms. This hindsight bound cannot rescue the rule.

For tags, reject full-train disputes among wearer rows as above. Match
the same tag within 1 ms on start and each input gap, uniquely, checking
focal, ID, name and day (REC suffixes can differ between releases).
For B require a further second before the W02 buffer. Unusable calls
still block adjacency. Cross-check the dispute screen with just B1–3
after scoring. These are retrospective source checks.

Add an earlier-date comparison because H lacks movement and group
activity. Use the nearest 15 scored trials on strictly earlier tag dates
or abstain. Median third gap, then the same adjustments. Sum absolute
differences scaled by 50 ms for each B gap and H, 0.5 s for onset delay,
three for each count of wearer and other starts over the 10 s before A,
5 m for depth and 10° for pitch, also their 5 s changes. Use trailing
five-sample medians ending 1 s before A (floor to 10 Hz) from
[Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture). This
secondary comparison has no bearing on the primary verdict. No spent
launch dates or additional fitting of the sex rule.

## After tags, before explanatory checks

[Tag freeze](https://github.com/Waland2/whales2human/commit/332a80b5f5bc385f4afa0d36fbc08d61f91600c7).
The rule lost on all five scoring dates. On 143 forecasts 16.812438
vs H 13.228665 ms. On 43 with movement analogues, 21.321309 vs
23.853998 but always updating gave 17.556063. The ordinary rotation
tail was only 20/10000 on tags. Check why this and the loss can coexist.
These are post hoc diagnostics on the same dates.

* Restrict shifts to the same recording and local role, then also the
  same side of 180 ms for each of A's first two gaps (pace cutoff
  from [T-82](../theories/failed/later-repertoire.md)). Count movable
  trials. Also replace A's actual third gap with the 2005 median
  conditional on its first two in both the vote and the copy. Check
  the original H on the identical 43 cases. No new selection rule.
* Drop any B sharing both of its first gaps within 2 ms with an
  alternate tag wearer that date, regardless of length. Screen possible
  echoes by dropping A and B with both opening gaps matching within
  2 ms. Check cases with any other mark near B4 across REC boundaries.
* Separate marker ranking from calibration. Report the best U accuracy
  over every cutoff along the fitted direction, in hindsight. Compare
  U within recording and by broad stage. Check the two repeat females
  in historical and tagged observations (Fork and Pinchy) and whether
  the same rhythm label dominates across dates. Verify the numerical
  bound for arbitrary decisions to copy against the baseline. A useful
  future sample needs more than two dates and multiple young whales
  of both sexes with independent localizations.

## Source checks after the independent recount

The S82R and WAV calculation reproduced 40 historical pairings. The
checker initially stopped in a disconnected fragment. Two unindexed
clips (1466, 1472) in the full S07 archive connect groups 577 and 634
as anticipated by #535. Neither contributes a forecast. No historical
pair passes the seven-mark acoustic screen. Also check each channel,
the displaced positions and whether file lengths fit the annotations.
Recounting tag rows independently reproduced all 143 primary cases.

For a separate, stricter tag sensitivity use the
[T-71](../theories/current/voice-marker.md) pulse-spacing tolerance.
Use only the first three clicks, requiring at least two available
within-click intervals from 1 to 6 ms per opening. At A1 use the median
of ≥10 earlier accepted wearer openings on that tag (third click
strictly before A1). Retain B within 0.10 ms and A farther than
0.10 ms from that reference. This addresses attribution uncertainty
only. Similar animals and incorrect pulse marks can defeat the check.
No change to the main sample, timing or verdict.
