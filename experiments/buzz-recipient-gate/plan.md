# Does a recent start on B tell us when A's buzz helps a forecast?

T01 · @SeiOkami with OpenAI Codex · 22 December 2026 · exploratory

At the start of B's minute, forecast whether its tag will mark a new
feeding buzz within 60 s. Test a fixed rule: an unexpected attributed
start on another tagged whale A raises B's predicted odds only if B
has a start in at least one of its previous two complete minutes.
This tests whether the other stream helps most when B is already
encountering prey. Persistent shared hunting or dive stage can make
the same association, including before A's cue.

[#1230](../../theories/current/buzz-history.md) reported a quiet-only
diagnostic for its running B-history comparison. [#1273](../../theories/failed/buzz-after-gap.md)
tested the timing of A's last five minutes after two B zeros. Here
compare fixed active-only, quiet-only and uniform policies against
the same both-tag forecast, with B's recent starts already included.
[#739](../../theories/failed/donor-switch.md) compared donor identity
for a vertical travel outcome. This test changes the gate on B,
with donor identity and action fixed. Those published results and [#1208](../../theories/current/buzz-placement.md)
were known at design. The gate has not been scored.

## Sources and eligibility

Use the [pinned reader and digests](../buzz-direction/score.py) for
Isojunno et al.'s [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and Wensveen et al.'s [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
Use UTC minute time, tag and row keys, baseline mask, first depth,
stroke measures and start flags. Reuse the original assignments,
ordering and coverage from [T-547](../buzz-within/plan.md) and
the [proximity audit](../../theories/failed/norway-pair-separation.md).
All encounters are spent. Keep both directions, tags and midnight
crossings of each deployment together.

| Use | Groups |
| --- | --- |
| Fit only | 2005 Jul 18–19 (199a/b/c), 2017 Jul 1–2 (182a/b), Jul 5–6 (186a/b) |
| Evaluate | 2019 Aug 29–30 (241a/b), Sep 1–3 (244a/245a), Sep 12–13 (255b/c), Sep 16–17 (259a/b) |

At issue B has depth ≥20 m and five preceding valid baseline
minutes. A has five valid baseline minutes through the latest bin
ending 30 to under 90 s before issue. The target needs a covered
baseline minute and a finite flag. Count missing/nonbaseline target
minutes by gate and cue and abstain. A zero is an explicit absence
of a marked start in a covered minute. It can include ongoing buzzes
and cannot establish silence. The archive clocks use minute starts.
The 30 s guard makes the marked cue precede the issue on the
tested clocks but cannot establish a received path. The summaries
lack direct arrivals, sample-level timing, filtering delays, drift
bounds and evidence to exclude masking and competing peaks. All
assignments rely on the study teams' wearer annotations. Only 241
has strong proximity evidence. The outcome is a mark on B's tag.

## Fixed forecasts and control

Use [#1208](../buzz-placement/score.py)'s joint context log odds C
and donor-start probability q, with the unchanged #547 fits trained
only on S148M (weighted by target minute, ridge penalty 10). The
context includes first depth at issue and available motion, strokes,
earlier flags and lag. It omits the latest A flag X. Add
d = log(1.5) × (X − q) to C for the uniform policy. Add d only when B
has a recent start for the active policy, and only when B has two
zeros for the quiet policy. Report B-only H and each subgroup's
incremental gain. Do not fit the gate, look ahead or adapt the models
on evaluation deployments.

Use an earlier B placebo: for each real decision, locate the last
complete B minute ending at or before its designated A cue minute
begins, and require it was itself an eligible forecast for this A–B
direction at this offset. Use C, q and the active gate from that earlier
decision, substitute X from the later A cue, and score the earlier B
target. This is a retrospective temporal check. Compare active minus
uniform improvement on the paired future and earlier targets and
give coverage losses. Rebuild both directions shifting the second tag
in each evaluation group by −15, 0 and +15 s, reversing the relative
sign with donor role. Freeze the set of scored B target keys to the
intersection of shifts. Confirm that deleting later marks leaves
features and gates unchanged. Report row-level misses privately.

## Metric and stopping rule

Use log loss, averaging minutes within deployments and deployments
equally. Require at least ten of each X value and each B outcome in
each gate on 241 and at least two other deployments. Insufficient
coverage is inconclusive. With support, nonpositive nominal saving
over either uniform or C retires this gate. To nominate a lead,
require at least .001 nats saved against both on the reported clocks,
an advantage over quiet-only and H, positive saving over uniform
on 241 and after omitting each deployment, and positive equal-group
saving over uniform and C at every tested combination of offsets.
Also require forward active-over-uniform gain larger than earlier
placebo gain on matched rows in at least three groups with at least
20 matched targets per group. Any other result is inconclusive.
Report losses, exclusions, counterexamples, per-deployment effects
and the central 95% range of the 256 ordered deployment resamples.
That range describes sensitivity to these deployments. The shifts
are diagnostic and do not measure uncertainty of the device clocks.

Run `python -IB experiments/buzz-recipient-gate/score.py DATA --rows ROWS.csv`
with the pinned archives in DATA and a private output path. Use a
separate recount of per-row decisions and losses. Seek new nearby
pairs with verified direct arrivals, uninterrupted behavior and
prey measurements for a prospective test.
