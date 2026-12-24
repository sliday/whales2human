# Do paired feeding-start alignments depend on the bout gap rule?

Proposed by @SeiOkami with Codex · exploratory reuse, not a replication.

## Question and nearest work

Across already-used paired Norwegian tags, does B begin a marked feeding bout
near A's marked bout onset more often than near a later positive minute inside
that same A bout, and does this contrast change when the number of intervening
unmarked minutes allowed within a bout is 1, 3, or 5? The within-bout anchor
controls for locally changing activity during a shared dive/foraging stretch.
The nearest results are [T-1263](../../theories/failed/buzz-stroke-coincidence.md)
(same-minute buzz/stroke forecasting failed), [T-1248](../../theories/failed/same-buzz.md)
(B's peak timing after A starts a buzz failed), and [T-1787](../../theories/current/prey-profiles.md)
(marked-minute depth overlap, not bout-onset alignment). We reuse their Norway
pairs and do not use the cycle-phase question in #1957. No audio confirms
arrival or caller identity; the test concerns table alignment only.

## Sources, rights, and groups

Use the supplied, unmodified S148M `mtab.Rd` (SHA-256
`966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`) and
S160W `Supplementary_data.Rdata` (SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`). Read
only S148M tag, `Start_UTC`, `nBUZZ`, `Session` and minute depth fields, and
S160W `ind`, `datetime`, `BUZZ_pres`, `depth_first`, `fitBool_baseline`.
Keep whole deployments as groups: 199a/b (2005), 182a/b (2017), 186a/b
(2017), 241a/b, 244a/245a, 255b/c and 259a/b (2019). For 182, retain only
Baseline minutes whose interval ends no later than 2017-07-01 22:18 UTC; for
186 use 2017-07-06 04:12 UTC, matching the source ledger. Exclude same-whale
double deployments 248 and 250. S148M is CC BY 4.0; S160W's supplementary
archive has no separate data license assumed. Publish derived counts only,
with source credits, no rows or local paths. All groups have prior use and
all results are exploratory.

## Frozen construction and score

On each tag's own UTC minute grid, a valid positive row is S148M `nBUZZ > 0`
with `Session == Baseline`, or S160W `BUZZ_pres > 0` with
`fitBool_baseline == TRUE`. A gap of G means G consecutive valid negative
minute rows; a missing, non-baseline, invalid, or non-60-second-adjacent row
always breaks the run. For G = 1, 3, and 5, group positive rows separated by
no more than G such negative rows into a bout. A bout onset is its first
positive row. Use the midpoint of its 60-second row as a time proxy, not an
exact event time. For 2005 S148M, add 7,200 s to `Start_UTC` to express its
documented two-hour offset from S95T Table 1 UTC; 2017 S148M and 2019 S160W
timestamps are treated as published UTC. Never force tag rows onto a common
minute grid.

For each ordered A→B direction and every eligible A bout, define one
within-bout control as A's earliest positive row at least 120 s after the
onset and still in that same A bout. An onset/control anchor is eligible only
when both tags have consecutive valid baseline rows covering the full ±120 s
window and finite depths at anchor. For each anchor, outcome = 1 if one
distinct B bout onset has a 60-second row midpoint at most 120 s from the
anchor row midpoint; otherwise 0. This binary anchor outcome can reuse a B
onset across distinct A anchors. The paired contrast is mean onset outcome minus
mean within-bout-control outcome. Report both rates, denominators, exclusions,
and contrasts for each direction, then equal-weight directions per deployment
and deployments separately; minutes, bouts, directions and tags are not
independent animals. No p-value or biological replication claim.

Do not assume sub-minute clocks are aligned. Recalculate all counts with B's
intervals shifted by −30, 0, and +30 s relative to A; the sign/rank stability
is a clock sensitivity, not a fitted correction. The 2019 minute-grid offset
check in [the paired-clock decision note](https://github.com/SeiOkami/whales2human/blob/84e6dac822cdf073624c2d8eb36655938741c19b/experiments/buzz-lead-lag/decisions.md) reports
pair offsets from −6.2 to +25.0 s; these do not justify selecting an offset
from outcomes. Report if any pair/gap/shift setting has no eligible controls.

## Failure and replay

The primary audit is the three fixed G contrasts with the same onset window,
each alongside the within-bout control and all three clock settings. The
pattern is gap-sensitive if the deployment-mean contrast changes sign across
G, or if its sign changes under either ±30 s shift; otherwise it is stable
over this declared grid. A nonpositive contrast at every G and clock setting
fails the predicted onset-specific alignment. Fewer than three 2019 pairs
with eligible onset/control anchors at any G is inconclusive; report all
pair-level results regardless. Strong rivals are shared time-varying dive
phase, prey and movement; within-bout controls reduce local nonstationarity
but cannot remove these common causes. Minute marks do not establish actual
buzz onset, hearing, response, prey capture, proximity, or causation.

After real Draft clearance, set `D` to the directory holding the two pinned
source files outside this checkout. Run from the worktree root with Python
3.11.9, `rdata==1.0.0`, `numpy==1.26.4`, and `pandas==2.2.3`:

```sh
python -I experiments/paired-feeding-start-alignment/score.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata"
python -I experiments/paired-feeding-start-alignment/check.py "$D/mtab.Rd" "$D/Supplementary_data.Rdata"
```

The independent checker will reconstruct eligible rows, bout starts,
within-bout anchors, matches, denominators and contrasts from source
locators. No outcomes have been calculated for this rule.
