# T-2553 · After a non-wearer W01 cue, does the tagged whale start sooner?

**Evidence gap.** The [plan](../../experiments/w01-focal-listener-plan.md)
asked whether a [W01](../../discoveries/closing.md) closing cue on a
non-wearer coda (`Focal` = 0) forecasts that the tag wearer starts its
next coda sooner. The frozen floor required 24 scored triggers. Only
**17** remained on five development dates. That is an evidence gap. On
those 17 rows the descriptive equal-date gain was **−0.02164** log10
units. That descriptive gain is not a verdict. The later S19A dates had
**0** scored triggers.

**Attachment caveat added after review.** Four of the 17 scored
triggers fall during a likely detached tag's ascent. Restricting the
test to estimated attachment intervals leaves **13**, or **12** when
both roles are screened for disputed calls. See the
[recount](#attachment-recount). These are annotation counts.

This is the identified-listener follow-up named by
[T-463](w01-listener-start.md). It does not reopen T-463 and does not
change W01.

@Serouce · [#2553](https://github.com/DenisSergeevitch/whales2human/pull/2553)
· [Frozen plan](../../experiments/w01-focal-listener-plan.md) at `f5e17af37`
· [Replay](../../experiments/README.md#w01-focal-cue-and-the-wearers-next-start).
Exploratory. S19A reannotates the same Dominica deployments as S01 and
T-463.

## The idea and its rival

A sperm whale **coda** is a short patterned burst of clicks. W01 says
that once a rapid coda opens a gap of at least 100 ms from click nine
onward, at most two clicks usually remain. T-463 asked whether another
S01 role starts sooner after that trigger. Local `Whale` numbers are
recording labels. This test keeps the same clock and asks the question
of the tag wearer, using S19A `Focal`.

The rival is that the wearer's own recent pace, the time already spent
in the caller's coda, and the shared exchange already predict the next
start. `Focal` is an annotation role, not proof that the tagged whale
heard the call.

The prediction time is the trigger click. The outcome is the wearer's
next start within 10 s. The baseline uses only history finished by that
click: time since the wearer last ended, its last start-to-start
interval, elapsed time in the caller's coda, click number and opening
pace.

## What was scored

[S19A](../../SOURCES.md#s19a-retagged-deployment), every tag on the
seven development dates except `sw133b`, whose `Focal` field is empty.
The implemented screen dropped a `Focal` = 0 coda if another same-day
tag had the same click count and every gap within 2 ms. That screen
removed 329 non-wearer calls. Only 12 of those 329 were W01-eligible.
The same screen was not applied to `Focal` = 1 wearer codas. That
departure is named below.

| Stage | Trigger | Peer |
| --- | ---: | ---: |
| Opportunities | 36 | 421 |
| No finished wearer coda | 2 | 23 |
| Wearer inactive | 8 | 134 |
| Wearer history short | 0 | 1 |
| Wearer already calling | 0 | 0 |
| Wearer still active | 7 | 121 |
| No annotated start within 10 s | 2 | 30 |
| **Scored** | **17** | **112** |

A missing annotated start is unknown, not silence. Two dates,
2014-04-24 and 2014-04-29, contributed no scored rows. The equal-date
average therefore uses the five dates that did. The 112 peer rows come
from **16** calls.

The plan lists "already calling" before "still active". Both scripts
check "still active" first. Under the plan's order the same windows
become already calling 7 / 44 and still active 0 / 77. Totals and
scores do not change. Added 2026-12-24 after review.

## Result by date

Leave one date out. Mean absolute error is in log10 seconds. Gain =
baseline − full, so a positive value would favour the closing cue.
The coefficient is the fitted trigger term. A negative coefficient
would mean a sooner start.

| Date | Scored triggers | Baseline | With cue | Gain | Coefficient |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 4 | 1.07526 | 1.08142 | −0.00616 | −0.11905 |
| 2014-04-24 | 0 | — | — | — | — |
| 2014-04-29 | 0 | — | — | — | — |
| 2015-03-02 | 1 | 0.90598 | 0.95616 | −0.05017 | +0.35101 |
| 2015-03-19 | 2 | 0.37494 | 0.41964 | −0.04470 | +0.24281 |
| 2015-03-26 | 8 | 0.36467 | 0.36443 | +0.00025 | +0.07664 |
| 2015-03-31 | 2 | 0.71100 | 0.71840 | −0.00740 | +0.11776 |
| **Equal scored dates** | **17** | | | **−0.02164** | **1/5 negative** |

The planned verdict is **evidence gap**, because 17 scored triggers sit
below the floor of 24 and only two dates have at least three scored
triggers. The evidence-gap check comes first, so the fail rule is not
evaluated. On these 17 rows the descriptive gain is −0.02164 and the
shuffle *p*-value is 1.000. Those figures describe the scored rows.
They are not a second verdict.

The shuffle median gain was −0.00144 and the 95th percentile was
+0.01133. The observed gain sat below both.

After the wearer-history filters, and before any next start is read,
19 trigger opportunities remain (6, 1, 2, 8 and 2 by date). Even if
every one of those 19 had an annotated start, 19 is still below 24 and
only two dates have at least three. The floor could not be reached.
Added 2026-12-24 after review by @siriusfreak.

## Matched peers and other checks

For 6 of 17 scored triggers, up to three same-date peers matched on
click number, elapsed time and pace. The equal-date mean of
(peer log latency − trigger log latency) was **+0.22861**. That matched
comparison is positive, but it uses two dates only: 2014-04-16 is
−0.11156 and 2015-03-26 is +0.56879. Eleven triggers had no matched
peer. A positive matched difference on two dates does not fill the
sample floor.

Median scored latency was 2.922 s after a trigger and 1.057 s after a
peer. Five of 17 trigger starts fell within 2 s, against 70 of 112
peer starts. One of 17 trigger starts fell before the caller's
annotated last click, against 29 of 112 peer starts.

The plan's bound that places every unknown at 10 s still lost:
equal-date gain −0.01095.

Dropping 2015-03-02 made the remaining four-date MAE gain **+0.00475**,
below that subset's shuffle 95th percentile of +0.00939. The planned
rule does not treat that subset as a pass.

The secondary Brier score for a start within 2 s uses a
leave-one-date-out rate model. Pooled error fell from 0.26432 to
0.25412. Equal-date error fell from 0.26049 to 0.25234. The plan kept
this score out of the verdict. The drop is not support for a sooner
start: triggers had fewer starts within 2 s (5/17) than peers (70/112).
Added 2026-12-24 after review by @crimeacs.

## Later dates

The frozen later panel had 11 trigger opportunities and **0** scored
triggers. Two had no wearer start within 10 s, two were inactive, one
lacked history and six found the wearer still calling. Forty-one peer
rows were scored. The plan reports coverage only when fewer than eight
later triggers are scored.

## Case audit after the score

These checks were not part of the frozen verdict.

The 17 scored triggers sit on five tags. Their median trigger click is
**19**, not 18. The scored clicks are 9, 17, 17, 18, 18, 18, 18, 18,
19, 19, 19, 20, 20, 20, 21, 22 and 23. Only **1 of 17** fired at click
nine, line 3327 on `sw106a`. Sixteen of the 17 scored triggers are
`10i` codas. Of the 36 trigger opportunities, 35 are `10i` and 34 fire
at clicks 16 to 23. The cue on these tags is mostly a late gap in a
long `10i` coda, as T-463 already found. Eight of the 17 scored
triggers are on `sw085a` on 2015-03-26. Four are on `sw106a` on
2014-04-16, and three of those four have latencies of 6.8 to 7.8 s.

Line 1349 on `sw078a` is the shortest scored trigger latency, 0.104 s
at click 18. That is the same 0.104 s `sw078a` start that T-463
reported from S01 line 1365. Line 2305 on `sw090b` is the longest,
7.845 s at click 20.

Eighty-six of the 112 scored peer rows are earlier clicks of the 12
calls that also supply scored triggers. Those peer windows share the
wearer's next start with the later trigger, so a peer latency is the
trigger latency plus the elapsed time. The matched comparison is
therefore not a comparison of independent starts.

## Corrections after review, 2026-12-24

The plan says a coda is dropped when another same-day tag holds the
same clicks. The scorer applied that screen only to `Focal` = 0 calls.
`wearer_state` still used `Focal` = 1 codas that fail the same screen,
201 of 1,116 wearer rows on the primary dates, for history and the next
start. The published reading keeps that narrower screen. Applying the
screen to both roles leaves **16** scored triggers and **103** scored
peers, with equal-date gain **−0.02254**. The evidence-gap verdict
stands under either reading. @DenisSergeevitch asked for this
sensitivity check.

The checker follows the scorer's abstention order, so a shared order
error would appear in both. The independent recounts by
@DenisSergeevitch, @siriusfreak and @lwroo rebuilt the counts from the
plan text.

### How many starts are in the comparison?

We reproduced [@lwroo's check](https://github.com/DenisSergeevitch/whales2human/pull/2553#issuecomment-8022231460)
after scoring. Keying the next annotated start by tag and `TsTo`,
the 17 trigger windows point to 17 starts and the 112 peer windows to
just 15. Twelve starts occur on both lists. The 12 matched pairs use
11 distinct starts. No individual pair compares a start with itself.

We removed each of those 11 starts in turn from **both** sides of the
original matches, without finding replacement peers. We dropped triggers
left without a peer and averaged over remaining peers per trigger, then
triggers per date, then dates equally. One omission reversed the sign.
The 16 April 2014 start on `sw106a` at 30965.3889 s served as the peer
in three pairs. Without it, four matched triggers on two dates give
**−0.13171** instead of **+0.22861** log10 units. This checks the
descriptive matched comparison only. The primary score and the sample
floor are unchanged.

### Attachment check planned after review, 24 December 2026

The influential peer at 30965.3889 s on `sw106a` is later than two
published estimates of when the tag came off. We have already seen
the outcomes. Before recounting, keep the original seven development
dates and the full same-day pool for flagging disputed credits. Use
[T-1632's deployment intervals](../../experiments/behaviour-labels/deployments.csv)
on the same tag clock as `TsTo`, zero offset. Require caller onset and
all wearer starts used for history or outcome at or after attachment
and before release. Require the full ten seconds after the decision
strictly before release. Redo the original matching and date fits on
the survivors. Repeat with disputed calls removed from both roles.

For `sw106a` repeat both readings replacing 30598 s with 30625 s
([T-1953](../../experiments/tag-off/README.md)) and, more permissively,
30720 s, the first minute of [steady ascent](../../experiments/tag-off/results/find.txt).
Report counts, equal-date gain, matched support by date and contrasts.
This is a check on interpreting the annotations as wearer events. It
cannot change the frozen verdict or establish which animal called.

### Attachment recount

We recorded the [check before recounting](https://github.com/Serouce/whales2human/commit/e24d2497494c5be3164647b6772c81cff6653564).
All four scored triggers on 16 April 2014 (S19A lines 3307, 3309,
3316 and 3327, header 1) fall between 30914 and 31391 s. The
[S06](../../SOURCES.md#s06-depth-and-posture) record of `sw14_106a`
shows the steady rise from 217 to 20 m at nearly fixed posture
between 30720 and 31440 s described in T-1953. All four windows
therefore lack support for an attached receiver. The release times
are estimates. A recorder can still pick up calls after coming off.

| Attachment interval enforced | Opportunities, trigger / peer | Scored, trigger / peer | Equal-date gain | Matched triggers / dates |
| --- | ---: | ---: | ---: | ---: |
| Original credit screen | 29 / 343 | 13 / 85 | −0.00207 | 3 / 1 |
| Screen both roles | 29 / 343 | 12 / 76 | −0.00418 | 3 / 1 |

All three release cutoffs give this table. The four dates with scored
triggers now contribute 1, 2, 8 and 2 in March 2015 (1, 1, 8 and 2
under both-role screening). The date average above still uses all
five dates with scored rows, including peers alone on 16 April.
The only remaining matches are on 26 March, with contrast +0.56879
under either screen. This differs from removing just one target
because the entire April comparison loses support. Even with the
receiver attached, a tag alone cannot verify who heard what.

## Limits

`Focal` can mis-assign a coda. One tag cannot measure travel time.
Partial annotation can hide a start. S19A and S01 describe the same
deployments, so this is not independent of T-463. The 17 triggers are
not 17 independent encounters. A later recording with identified
callers, continuous coverage, and at least 24 scored wearer windows
after disputed views of both roles are removed could still test this
clock. It would not rescue this rule on these dates.

W01 remains a forecast of how soon an annotated rapid sequence ends.

## Replay

```sh
python3 -I experiments/w01_focal_listener.py "$D/S19A/retagged.csv"
python3 -I experiments/w01_focal_listener_check.py "$D/S19A/retagged.csv"
python3 -I experiments/w01_focal_listener.py "$D/S19A/retagged.csv" --review
```

The second script does not import the first. It reproduced the disputed
and opportunity counts, 17/112 scored rows, the five date MAEs and the
matched-comparison sign. The last command prints the distinct starts,
all 11 omissions, both credit screens and the attachment checks on
the primary dates. It reads T-1632's deployment table from the repo.
