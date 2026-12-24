# T-463 · Does a W01 closing cue make another voice start sooner?

**Retire this forecast.** At the click where [W01](../../discoveries/closing.md)
first sees a long gap, adding that cue did not help predict when the other
annotated voice would start its next coda. On the five development dates
that had scored rows, the date-averaged error **rose** by **0.00556**
log10 units. On that frozen fit the trigger coefficient was positive in
every scored fold. **937 of 1,000** within-recording shuffles did at
least as well. A matched comparison also failed to show a sooner start.
This does not change W01.

A later case audit, written after that score, does not rescue the rule.
It does narrow the claim. The 34 scored triggers sit in **12** recording
stretches. Their median trigger click is **18**, not 9. Only **1 of 34**
scored triggers fired at click nine. Half had no matched peer at the same
click. The 233 peer rows come from **37** calls.

@Serouce · [#463](https://github.com/DenisSergeevitch/whales2human/pull/463)
· [Frozen plan](../../experiments/w01-listener-start-plan.md) at `e32a1e03`
· [Replay](../../experiments/README.md#w01-closing-cue-and-the-next-start).
Exploratory. The seven S01 development dates already supplied the W01
ending counts.

## The idea and its rival

A sperm whale **coda** is a short patterned burst of clicks. W01 says that
once a rapid coda opens a gap of at least 100 ms from click nine onward,
at most two clicks usually remain. If another whale can hear that
slowdown, it might start its next coda sooner than after a comparable
call that has not yet slowed.

The rival is that the other voice's own recent pace, the time already
spent in the caller's coda, and the shared exchange already predict the
next start. Local `Whale` numbers are recording labels, not proven
animals.

The prediction time is the trigger click, not the annotated last click.
The outcome is the other role's next start within 10 s. The baseline
uses only history finished by that click: time since the recipient last
ended, its last start-to-start interval, elapsed time in the caller's
coda, click number and opening pace.

## What was scored

[S01](../../SOURCES.md#s01-dominica-dialogues), one primary tag per
development date. A coda was dropped if another same-day tag had the
same click count and every gap within 2 ms. That screen removed 266 of
2,453 primary-tag rows. `sw114b` then had no W01-eligible call.
`sw119b` lost 75 of 94 rows as disputed views and also had none left.

| Stage | Trigger | Peer |
| --- | ---: | ---: |
| Opportunities | 69 | 712 |
| No other finished role | 5 | 50 |
| Recipient inactive | 8 | 143 |
| Recipient history short | 2 | 14 |
| Recipient already calling | 1 | 0 |
| Recipient still active | 14 | 226 |
| No annotated start within 10 s | 5 | 46 |
| **Scored** | **34** | **233** |

A missing annotated start is unknown, not silence. Two dates,
2014-04-24 and 2014-04-29, contributed no scored rows. The equal-date
average therefore uses the five dates that did.

## Result by date

Leave one date out. Mean absolute error is in log10 seconds. Gain =
baseline − full, so a positive value would favour the closing cue.
The coefficient is the fitted trigger term. A negative coefficient
would mean a sooner start.

| Date | Tag | Scored triggers | Baseline | With cue | Gain | Coefficient |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | sw106a | 3 | 0.63307 | 0.63542 | −0.00234 | +0.05788 |
| 2014-04-24 | sw114b | 0 | — | — | — | — |
| 2014-04-29 | sw119b | 0 | — | — | — | — |
| 2015-03-02 | sw061b | 17 | 0.68781 | 0.70726 | −0.01945 | +0.32436 |
| 2015-03-19 | sw078a | 3 | 0.39763 | 0.40429 | −0.00666 | +0.11799 |
| 2015-03-26 | sw085a | 8 | 0.33045 | 0.32808 | +0.00237 | +0.05422 |
| 2015-03-31 | sw090b | 3 | 0.84778 | 0.84949 | −0.00172 | +0.06262 |
| **Equal scored dates** | | **34** | | | **−0.00556** | **0/5 negative** |

The frozen rule fails if the date-averaged gain is ≤ 0 or the shuffle
*p*-value is > 0.20. Both happened. Support also needed a positive gain
on at least 5 of 7 dates and a negative coefficient in at least 5 folds.
Neither held.

The shuffle median gain was −0.00141 and the 95th percentile was
+0.00549. The observed gain sat below both.

## Matched peers and other checks

For 17 of 34 scored triggers, up to three same-date peers matched on
click number, elapsed time and pace. The equal-date mean of
(peer log latency − trigger log latency) was **−0.24576**. That matched
comparison does not support a sooner start after the cue. Only
2015-03-02 and 2015-03-26 had a positive matched difference.

Median scored latency was 2.863 s after a trigger and 2.386 s after a
peer. On 2014-04-16 the three trigger medians sat at 6.787 s against
0.323 s for peers. Only 1 of 34 trigger starts fell before the caller's
annotated last click, against 31 of 233 peer starts.

The plan's bound that places every unknown at 10 s still lost:
equal-date gain −0.00384, coefficient positive on every scored date.

Dropping `sw061b` made the remaining four-date MAE gain **+0.00715**,
above that subset's shuffle 95th percentile. The coefficients on those
four folds stayed **positive** (+0.237 to +0.365). A smaller error with
the wrong sign is not the planned sooner-start effect, and the primary
score had already failed.

## Case audit after the score

These checks were not part of the frozen verdict. They ask whether the
primary score hid a listener effect, or treated repeated clicks as
independent starts.

**The scored cue is mostly a late slowdown in a long coda.** Of 34
scored triggers, 33 ended within two further clicks, so W01's ending
forecast still holds on this subset. The exception is line 1762. Median
trigger click was 18; peer rows had median click 13. A click-nine-only
slice left **1** scored trigger and 30 peers, too few to fit.

**Peer rows repeat the same calls.** 233 scored peer rows come from 37
calls. Twenty-six of those calls contributed at least five scored
clicks. A post hoc collapse that keeps each trigger and only the last
scored peer click of each call still lost: equal-date gain **−0.03199**.
On that collapsed set the trigger coefficient was negative in 4 of 5
folds, so the frozen positive sign is not a stable description of
"later starts". The planned direction still failed.

**The secondary Brier score depends on the average.** The plan asked
for a Brier score for a start within 2 s and did not say whether to
pool rows or average dates, or how to turn the latency model into a
probability. The committed calculation leaves one scored date out.
The baseline probability is the training-set share of starts within
2 s. The full probability is that share among triggers or among peers.
This uses only the trigger flag, not the history features of the
primary latency model. Pooling the held-out rows raises Brier error
from 0.36117 to 0.37562. Averaging the five scored dates equally
moves it from 0.31900 to 0.31603. Neither figure changes the primary
equal-date log-latency verdict.

**Seventeen triggers had no matched peer** at the same date and click.
Most of those were clicks 16 to 22, where untriggered peers are scarce.

**The short cases are not anticipation.** Line 1365, `sw078a`, is an
18-click coda whose W01 trigger is the last click, at 3259.521 s. Role 1
starts at 3259.625 s, 0.104 s later. That is a start after the annotated
ending. Line 1762, `sw085a`, is the only scored trigger whose next start
fell before the caller's last click: role 1 starts at 2289.661 s, and
the 21-click coda ends at 2290.031 s. That call is also the W01 miss,
with three clicks left after the trigger.

**Several "recipients" are short-coda roles beside a long-coda train.**
On `sw106a004_30827`, lines 3213 and 3215 are 23-click role-2 calls.
Role 1 nearby makes 4- and 5-click calls. After line 3213 ends at
30914.363 s, the next role-1 start is line 3214 at 30920.936 s. The
scored latency from the trigger is 6.787 s, and the wait after the
annotated ending is 6.573 s. That is the time until the later short
coda, not a start locked to the slowdown. Line 3219 on the same stretch is a 25-click call with
one gap of 0.9 ms; the plan's all-gap 15 ms screen dropped it.

**Fourteen further trigger opportunities were excluded** because the
scorer marked the chosen other role as still inside a coda at the
trigger click. Nine of those were on 2015-03-02. The plan asked to count
"already calling" and "last coda still active" separately. The scorer
checks the active overlap first, so those two plan classes are merged in
the printed table. A separate reading of the plan recovers the same
34/233 scored rows: trigger abstentions would then be already calling 13
and last coda still active 2, and peer abstentions already calling 106
and last coda still active 120. Twelve of the 14 implementation "active"
trigger exclusions also meet the already-calling rule.

## Review checks after the score

[@vezmenov](https://github.com/vezmenov) rebuilt the opportunities
independently and recovered the same 69/712 opportunities, 34/233 scores
and −0.00556 gain. A recount here matches that rebuild.

The 267 scores point to **38** distinct next-start rows. One next-start
row supplies 22 scores, and 23 next-start rows appear on both sides of
the comparison. Weighting each score by the inverse of how often its
next-start row appears gives equal-date gain **−0.00749**. Weighting by
caller row gives **−0.00941**. All five trigger coefficients stayed
positive under both weights. These weights are retrospective.

The frozen scorer also requires every gap in the caller to be at least
15 ms, while W01's opening rule uses only the first eight gaps.
Restricting that check to the opening gives 70/727 opportunities and the
same 267 scores. Dropping the cross-tag disputed-view screen gives
34/237 scores and gain **−0.00249**. Both screens were in the frozen
plan. The negative verdict does not depend on them.

## Plan and score notes

The plan asked for seven date MAEs. Two dates had no scored rows, so the
equal-date average uses the five dates that did. The support rule asked
for a positive gain on at least 5 of 7 dates. With only five scored
dates, that required every scored date to gain. The observed count was
1 of 5. The shuffle in the scorer
permutes scored rows within each date and recording, not every eligible
opportunity. The planned Brier score was computed after the first score
and is reported above as a secondary check. None of these notes changes
the failed verdict.

## Counterexamples

- S01 line 3215, `sw106a`, 2014-04-16: a 23-click role-2 coda triggered
  at click 21. The other role's next annotated start came 7.793 s later.
- S01 line 410, `sw061b`, 2015-03-02: a 19-click role-1 coda triggered
  at click 18. The next role-2 start came 9.591 s later.
- S01 line 1365, `sw078a`, 2015-03-19: a trigger on the last click was
  followed 0.104 s after the coda ended. Short cases exist. They did
  not make the cue beat history.

## What this cannot exclude

Roles are local to a recording. One tag cannot measure travel time.
Partial annotation can hide a start. The 34 triggers are 12 recording
stretches, not 34 independent encounters. `sw114a` has one dialogue row
and no W01-eligible call, so 24 April stays empty on the alternate tag
as well. `sw119a` lost 75 of 95 rows as disputed views and also had no
eligible call left. A later recording with identified callers could
still test a different listener endpoint. It would not rescue this rule
on these dates.

W01 remains a forecast of how soon an annotated rapid sequence ends.
This test asked a different question: whether that slowdown predicts
another voice's next start. [T-2553](w01-focal-listener.md) later asked
the same clock of the S19A tag wearer and found too few scored windows.

## Pre-confirmation selection audit

[@SeiOkami](https://github.com/SeiOkami) with OpenAI Codex · [#1915](https://github.com/DenisSergeevitch/whales2human/pull/1915) · [plan](../../experiments/w01-preconfirmation-plan.md) · [report and replay](../../experiments/w01-preconfirmation.md).

The T-463 clock began at the click that completed a 100 ms gap, although a listener could first hear the gap reach 100 ms before that click. On the prefix-only rule, 101 screened S01 codas yielded two click-nine boundary cases and 68 later warnings. No other-role start was listed in the open interval from the 100 ms deadline to the completing click. An other-role start was listed within ten seconds for 55 of 68 warning windows, but this partial table does not say whether an unlisted start was absent. The T-463 recipient-history filter retained 33 later starts, all after the completing click; 29 opportunities failed its recipient eligibility rule and six had no listed start. The exact T-463 whole-coda minimum gives 67 later warnings; the difference is one coda with a <15 ms gap after the first eight gaps and before its warning. The same-day duplicate screen is retrospective, not a cue available to a listener. This is a selector audit on spent S01 annotations; it does not establish hearing, response, identity or silence, and does not change the T-463 failure or W01.

## Replay

```sh
python3 -I experiments/w01_listener_start.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/w01_listener_start_check.py "$D/S01/sperm-whale-dialogues.csv"
```

The second script does not import the first. It reproduced the disputed
and eligibility counts, 34/233 scored rows, the five date MAEs and the
matched-comparison sign.

[W01](../../discoveries/closing.md) · [T-189](identity-reply.md) ·
[T-359](recipient-clock.md) · [Plan](../../experiments/w01-listener-start-plan.md)
