# Is 1+1+3 more frequent when a local voice rejoins an exchange?

@embriodead with Codex. Exploratory T02 follow-up to #446 (audience
size), #189 (reply time), #204 (regional rhythm copying), #1000 (joins).
S24G motivates the label. We cannot infer a greeting or affiliation.
Known before scoring: previous results, annotation counts, nominal dates,
coverage and timing-only availability by tag using reported Duration.
No target-type counts across these pauses inspected. Reused recordings.

At the first marked click of B predict its published S19A guy_coda_type
is 1+1+3 more often after a long interruption. Within one REC and local
Whale stream require previous B onset in (0,60] seconds before t; long
means >=10 s onset to onset. Require a distinct role to have started
after that previous onset and completed by t−0.25 s. Use latest such
completion A. Require previous B completed by t. Reconstruct endpoints
by summing positive stored gaps, reject incomplete histories, onset or
completion ties and missing prior labels. Require an observed target
label for scoring, keeping the other published types together. Count
missing outcomes separately. No inference from unmarked time.

Compare long vs short within REC, B role, previous B identity flag and
A identity flag. This holds recent repetition and immediate copying fixed.
Weight mixed strata by nLong*nShort/n; mean paired binary difference per
date, then equal date weights. Report raw, stratified and unmatched,
counts by role, wins with discordant outcomes, date deletions and exact
whole-date sign flips (symmetric differences assumption, one-sided).
No training or target-driven settings. Require >=30 supported long
returns across >=5 dates, >=2 later dates. Lead requires >=10 percentage
points, upper tail <=.05, positive development and later date means and
all date deletions positive. Retire this directional prediction if with
coverage both panels are nonpositive. Otherwise inconclusive.

Controls fixed before scoring: contrast the preceding B pair (unadjusted
before vs current type change by pause class), rotate outcomes by one
within each REC and B role in onset order, require A role fixed too,
exclude candidates with any other role active at t, omit 061b, limit B
to role 1, split by A flag, and restrict comparison to five-click
targets only as a descriptive count control. Shift all other streams
by ±0.10 s relative to B. Report fragility. Diagnostic forecast: estimate
base probability from OTHER dates for the two binary history flags
(add one success and one miss). Double odds only at long gaps. Score
Brier per date on all long cases, keep short unchanged. No retraining
on later dates: use leave-one-date-out among early, and early only for
later. This is a fixed update, evaluated separately from the association.

Use S19A aab40e2, S01 DominicaCodas.csv 7228c8e for date/clan audit
only (as #446). Verify both hashes. Single views 106a 114b 119a 061b
078a 085a 090a early and 091b 097a 100b 115b 133b 134a previously
scored later. Exclude EC2 sw103a. No duplicate views counted. Other
views only for sensitivity: drop targets with another same-date tag
of equal click count and each gap within 2 ms. Repeated individuals
and units may span days. Tag seconds, within-view only. No sample rate,
drift, direct-path, echo, masking or motion checks available here.
No claim of wearer attachment or hearing. A may not have reached B
and B may already be preparing the call. The estimand is conditional
on an annotated return. Record observed spans, not continuous coverage.
Independent recount of primary pairs required. Run python -I
experiments/return_identity.py ../whales2human-inputs --rows.

## After the primary score

Raw 94/170 vs 642/1031. Conditional difference -7.89 points across
ten dates, early -13.14 and later zero. This retires the directional
prediction as specified. The next-label rotation also went negative.
Do not interpret the opposite direction as a discovery. Check whether
the conditional difference comes from failing to repeat an existing
1+1+3 or from reduced adoption. Split the original strata by previous
B flag. Compare generic exact-type persistence (same guy_coda_type as
previous B), keeping current strata, then fixing previous exact B type.
Count informative dates, leave out the truncated sw061b00 REC, require a
previous B within the same 60 s also before the prior B with identical
previous type (longer run), and inspect contrary locators. Separately
match time since A ended in bands [.25,1), [1,3), [3,10), [10,infinity).
These are exploratory checks on used dates; no additional decision rule.

## Transfer diagnostic after observing reduced repetition

S19A exact type repetition dropped 15.78 points, 17.12 after fixing
the previous exact type. Check a narrower proxy on S04 as a descriptive
transfer. Before scoring the proxy, inspected worksheet format, verified
27 pinned digests, know S04 timing from #204, #359 and social swaps.
Keep the two dates separate, binary 0/1 sheets only, >=2 clicks.
Repeat without the two disputed sheets. Focal is a local annotation,
not a verified animal. All clocks on one sheet. Never combine panels.
Use the same time, exclusion and matching rules. Classify exact fives
as regional-like when min(g1,g2)>max(g3,g4) and g1+g2>=1.4(g3+g4)
(#204 shape). Count repeat of the previous B click count as a proxy for
type persistence. Apply both proxy outcomes also to S19A. No claim of
replication for a different endpoint. Report sparse coverage.

## Last falsification before stopping

Shape changed sign on both May days. Count repetition fell in all
three panels (−12.5, −15.3, −19.1 points). Different previous counts
could cause this. Independently rebuild the proxy cases. Match the
exact previous count as well and then the exact cue count, with
the two pattern flags. Check first scored occurrence per observation
for repeated windows by pairing closest-in-time long and short events
without sharing any of their three rows. Report insufficient support
instead of searching for new cutoffs. No new primary hypothesis.

## Does the count result improve a forecast? 2026-12-22

Exploratory continuation after the table above, on the same branch.
The counts and sign reversal on May 23 with exact matching are known.
Unlike #225 (overlap) or #1159 (opening changes and advance pause
prediction), at the **first marked click of the return** predict whether
the completed series will have the same count as the previous B. Keep
the event rule, panels, single views, 10 s threshold and 60 s cap above.
Use published nClicks for S19A and timestamp count for S04. No movements
or identities inferred. Evaluate 103a (12 April 2016, EC2, all 14 RECs)
once separately. Its metadata and other published analyses are known,
its count result here is unseen. No pristine confirmation set.

A common count, a stable run or A using the same count could explain
persistence. Estimate repeat probability with one added hit and miss
per cell defined by previous B count being five, B having repeated
its count on the last two completed marks (same recording, prior onset
within 60 s of previous B, missing grouped with no), and A matching
the previous B count. Compare against halving these odds on long
returns. Score Brier loss on long returns only (unchanged elsewhere).
Leave out the target date among the seven early views, use all seven
only for each other panel. Average dates equally within panel.
Candidate requires at least .005 gain in early and spent EC1 panels
and improvement on both May days, with >=5 long returns on each May
day and >=2 supported dates per EC1 panel. Retire the fixed update
if adequately covered and worse on either EC1 panel or both May days.
Otherwise inconclusive. Show each date, misses, deletion range and
exact signs under symmetric date effects. EC2 descriptive only.

Additional comparisons, no selection. Score history without A versus
history with A on all returns, separately with the long adjustment.
On the same long returns check removing ongoing competitors, omitting
the two disputed May sheets, deleting sw061b00, using B role 1 only
and shifting other starts and ends by +/-100 ms. Fit on unchanged
training dates and vary evaluation eligibility. For a retrospective
control permute target counts within recording, B role and pause class.
Compare observed repeat rate to the exact mean over all permutations
in each class (including fixed points), using only strata with >=2
of each class and the same mixed weights as above. This preserves
count diversity but breaks adjacency. Report weak support as such.
Reconstruct and rescore from raw files with a second implementation.
Run python -m experiments.return_count "$D" and replay the check
below with --may. No further cutoff searches.

### Audit after scoring the count forecast

The fixed update lost on both EC1 panels and improved on both May
days and 103a. No refit. Small groups allow more self-matches in
the permutation control, especially after long gaps. Also exclude
each self-match from the decoy average (multiply excess by n/(n-1)
within each arm). Report event-weighted loss to expose day imbalance.
Check the retrospective exclusions for incomplete other marks by
retaining unknown endings as ineligible cues instead of rejecting the
whole return. A completed-series annotation is not available at the
first click of an ongoing competitor. Recount from Decimal times and
compare every primary prediction. Keep the initial verdict.

## Eligibility clarification after scoring, 2026-12-24

This records the original implementation after [review](https://github.com/DenisSergeevitch/whales2human/pull/1170#pullrequestreview-6459642761).
The earlier plan and scores stand. The [alternative readings](return-identity-results.md#endpoint-and-tie-audit)
are retrospective checks.

For S19A round each decimal onset and interval separately to the
nearest nanosecond (ties to even). For n = nClicks up to 40, add
ICI1 through ICI(n−1) to TsTo only if every one of those slots is
strictly positive after rounding. A zero inside this block or n > 40
leaves the end unknown. A 0.0000003 s gap counts. Ignore later slots
even if positive. S04 uses the first and last nonblank click times
from column five onward, rounded separately to nanoseconds. Keep
only strictly increasing series of at least two times from the first
worksheet whose role column contains exactly the set {0,1}.

Within a tag and REC (one sheet for S04), order by onset then source
row. For each marked B at t apply these exclusions in order.

1. Take the immediately preceding same-role row P. Exclude missing P
   or a gap over 60 s. Then exclude an equal onset, unknown P end or
   P end later than t. Never search backwards for a replacement.
2. Consider all other roles starting strictly between P's start and t,
   including those starting before P ends. Any unknown end in this
   interval excludes the return, even with another valid cue. An unknown
   end outside it does not. The target needs no known end for eligibility.
3. Require at least one such row ending at or before t − 0.25 s.
   Choose the latest qualifying end. Reject a tie at that maximum or
   any other-role onset in the recording exactly at either boundary
   (P's start or t). Earlier tied completions alone do not exclude.
   For the clock checks shift all other-role starts and ends together
   before those comparisons.

For the repeat-history flag use only the same-role row immediately
before P. It must start strictly earlier and within 60 s of P, end
by P's onset and have P's count. Otherwise set the flag to false.
This flag never excludes a return. Empty training cells get p = 1/2.
