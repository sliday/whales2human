# T02 · Stability of the extremes

2026-12-22 · @Nafarion with OpenAI Codex · exploratory.
Closest [#1723](https://github.com/DenisSergeevitch/whales2human/pull/1723)
found 11/11 extreme comparisons in the pre-2011 S01 catalogue shared with
[#1275](../../theories/current/caller-by-type.md). Test whether *each*
extreme stays extreme and beats the middle under another partition.
[#1572](../../theories/current/caller-depth.md) shares S19A views. Test
caller ID given depth rather than depth given a coda. No fresh data.
No claim of dominance, audible cues, independent receivers or behavior.

## Selection and extreme ranks first

Use [#1275 reader](../caller-by-type/run.py) old only. S01 DominicaCodas
through 2010, day/month/year also with hyphens. Four numeric ID digits
except 0000 and 9999, one alphabetic unit character, nonempty CodaType
without NOISE, 3–10 clicks, positive Duration and n−1 positive ICIs.
Exclude every duplicate gap vector within day and count among all rows.
Pace = mean ICI rounded to 0.1 microsecond ticks. Within unit, type, count
and day take IDs with >=2 series. Per ID in CSV order use odd rows for
ranking, even for scoring, ordinary medians. All unordered triples, skip
training ties. Repeat #1723 fastest vs slowest credit (half ties), then
require unique first, middle or last place separately (a tied place fails).
Compare mean extreme retention minus middle, averaging triples within
day then days. Controls:

* Independently permute test medians among eligible IDs within each
  day/unit/type/count, retaining shared whales across overlapping triples
  in a cell. Enumerate all assignments across cells with qualifying triples.
  Report fraction at least observed. This tests no test-rank information.
* Randomly reorder rows within each ID cell 999 times (Python Random 1724,
  sorted cells and IDs, fresh copies), recompute odd/even. Retains ordinary
  caller differences, no chronological assumption. Also first floor(n/2)
  vs rest. Compare extreme pair vs two adjacent pair agreements. Measure
  role percentages under the same scoring rule, avoiding asymmetry.
* Retain an extreme-position lead only if >=10 points vs middle, exceeds
  97.5th percentile under permutation, positive on dropping each date and
  under half split. Do not infer intrinsic advantage if ordinary within-ID
  splits reproduce the apparent lead.

## Time scale and context

All 14 [registered](../../tools/encounters.csv) S19A days (dm106,114,119,
061,078,085,090,091,097,100,103,115,133,134), reused. Join by original
row (header 1), assert tag in [context](../galapagos-ocean/extensions/dominica/retag_context.csv).
Use #1572 filters Focal starts with 1, motion ok, dual_credit 0, depth present.
Also Whale 1, valid ID, unit and type as above, 3–41 clicks with all n−1
intervals positive. No threshold on depth for time. Use intervals in seconds
and TsTo within tag only. No propagation adjustment. Work at coda end.

* For each target find nearest fully ended earlier start of same ID, tag,
  named type and count per onset-lag bin (0,60), [60,600), [600,3600),
  [3600,infinity) seconds. Compare absolute log pace error to first bin
  **on the same targets**. First ten qualifying targets per tag per comparison
  in onset then row order. Across days in old S01 compare same ID/unit/type/
  count daily median to closest earlier day in 2–30, 31–365 and >365 days.
  Exclude adjacent dates. Match later bins against 2–30 on same target.
  Report unpaired support. Require >=.02 more error on >=4 dates with positive
  difference on every deletion to suggest decay. No interpolation across gaps.
* S01 ID from one complete coda. Hold out whole date. Among IDs with that
  count on another day classify by nearest vector of log ICIs (Euclidean,
  centroid of per-day means, days equal). Compare count-only vs exact type
  vs type and known unit vs type and known same-day roster (IDs listed
  that day across all types in the unit, optimistic ceiling for availability).
  Hold queries fixed, true ID and at least one rival with exact type and unit
  in training. Report singleton shares, uniform chance and accuracy beyond
  chance. Roster uses outcome information, never a field predictor.
* S19A depth given. Compare type-only vs depth-matched templates with
  identical candidates. Depth bins <20, [20,40), >=40 m. Exclude all
  training days within one calendar day of target. Require true ID and
  rival of same type/count with training observations in that depth band.
  Also check joint unit and depth support. Unit or roster without depth
  uses separate S01 sample. No matching anonymous whales to IDs.
* Split classifier ties equally (distance within 1e-12), equal target dates.
  Require >5 points beyond baseline after subtracting uniform chance, >=4
  dates, direction stable deleting any date. Report sparse comparisons as
  inconclusive. About 194 independent binary trials for .60 vs .50 at 80%
  power and two-sided .05, clustered data less informative. Independently
  verify primary cases. Run run.py DIR > OUT then check.py DIR OUT.

## 2026-12-22 implementation note before clock and ID scores

Use tag code in tools/encounters.csv for day (some Date month tokens
are localized). Require unit and ID formatting from the first section.
S19A uses the first n−1 gap fields. Nearest prior start ties prefer larger
CSV row. Daily medians use all retained old rows. ID training day means
are per name across all units unless unit filter specified. S01 same-day
roster is drawn from retained old rows. In all comparisons score each
query, average within target day then across days. Permutation tail tests
are inclusive. Random-split perfect agreement can involve fewer eligible
triples after ranking ties, so count perfect results on all 11 too.

## After main scores

Short references won on average in all five lag comparisons. Test the
strongest context rival on the selected cases. Restrict all three focal
marks to one depth band, then also one REC (restore sw061b00 using the
unique S01 sw061b REC characters 7–9 within 0.1 ms of TsTo as #1723).
Keep caps fixed, no replacements. Repeat with first case per tag and
equal case counts for the two daily references. Compare shorter vs older
error wins with ties half. Test paired sign flips of date differences
(all 2^D, two-sided absolute mean, inclusive). Descriptive, not independent.
Depth plus unit supported 127 rows. On these same queries and same names
in unit compare type vs depth-matched training. Remove roster singletons
in the catalogue. Both are post-score. Report the worst influence of one
date. ID accuracies reported as means over dates, not raw pooled counts.

## After time and context controls

Short lags can capture temporary conditions. To check identity directly,
take each old catalogue target ID/day/unit/type/count median. In each
day bin choose the latest earlier day with both that ID and at least one
other ID of that same unit/type/count. Compare absolute log errors from
the target ID and median of other ID medians from that identical day.
Report wins, dates, influence and signs as above. Also score the same
targets across bins where both exist. This extends #1267, no new sample.
