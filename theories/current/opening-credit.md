# How much does identifying a coda opening add to the clicks?

T02 · [#2170](https://github.com/DenisSergeevitch/whales2human/pull/2170) · @ormeilu · 23 December 2026 · exploratory
· [Plan](../../experiments/opening-credit/plan.md) · [Replay](../../experiments/README.md#opening-credit)

**The opening label kept 8.5% of its earlier gain.** It helped on 12 of
13 dates, but only 14 returns on two dates let us directly compare different
opening counts at identical recent click counts in all five time bins.
We required 20 on five dates. The result is **inconclusive**. The forecast
also fell short of the planned quarter, even without the busiest date.

## What was being predicted?

Take pauses after a tagged whale B's last marked coda. At the same elapsed
time on the same tag, which pause ends now with another B coda?
[Earlier state](../failed/earlier-state.md) showed that knowing another
voice A had just started helped answer this question. A simpler explanation
is that any burst of clicks can reveal the timing of an exchange.

We gave the model an extra stream of click times, stripping the speaker
and coda boundaries from that stream. We kept each distinct timestamp once
and counted clicks in five 200 ms bins in the last second, plus the two
preceding seconds separately. We also included presence and recency.
These are still selected, annotated clicks. The baseline uses earlier roles,
rhythm, recent activity and B's depth, pitch and acceleration up to 1.5 s
before the comparison. The sampling rule needs B's labels.

## Scores on the same pauses

Each date is scored by a model fitted on the other dates. Larger gains
mean more probability assigned to the observed return. Units are mean
nats per return. These conditional comparisons cannot give alarms per hour.

| Addition | Reference | 860 returns | Refit without March 2, 482 returns |
| --- | --- | ---: | ---: |
| A openings in last second | State | +.045874 | +.035718 |
| Pooled click pattern | State | +.037110 | +.022243 |
| A openings | State and pooled clicks | **+.003900** | **+.005319** |
| A second clicks instead | State and pooled clicks | −.001875 | −.002279 |
| A openings with click three already marked | State and pooled clicks | −.000207 | −.001341 |
| A openings, withholding final 200 ms | State and shortened click history | +.005352 | +.003941 |
| A second clicks, same cut | State and shortened click history | −.005796 | −.000423 |

The pooled clicks alone gained 80.9% as much as the opening count alone.
The joint model gained .041009 over state, **less** than using the opening
count alone. The extra predictors can hurt on held dates. The 8.5% compares
two improvements over different baselines, not shares of a biological effect.
Without March 2 it was 14.9%.

Of 860 returns, 229 had an outside opening in the previous second,
167 had a second click and 62 had an opening with three clicks already
marked. The last condition reduced coverage and changed which calls qualified.
The lead check holds state and eligibility fixed. At comparison time t,
the last usable click must precede t−0.2 s. We measure recency from
that cutoff to the last click, capped at one second (one if absent).
Presence covers [t−1 s, t−0.2 s). The check still uses the original
state and cannot establish how a live detector would perform.

In a [review check](https://github.com/DenisSergeevitch/whales2human/pull/2170#pullrequestreview-6485595077)
on all 860 returns, measuring recency from t instead gave +.005553 for
openings and −.005737 for second clicks. Only the recency feature changed.
We kept the same cutoff for available clicks and refit each fold.

## How many direct contrasts?

The starting count varied within 764 comparisons on 12 dates. But matching
the actual pause to a rival with identical counts in the five recent bins
and a different opening count left 14. The observed return had the higher
count in nine, the first eligible rival in five. Twelve came from March 2.
Two examples cover all the rest, on sw085a, March 26. Lines refer to
[S19A](../../SOURCES.md#s19a-retagged-deployment), header line 1.

* B returned on line 1775 after 1773. The competing pause followed 1546.
  Both had counts 0, 0, 1, 0, 1 from oldest to newest. The observed pause
  had one outside opening and the rival had none.
* B returned on line 1767 after 1764. The rival followed 1782. Both had
  counts 0, 0, 0, 0, 2. The observed pause had one opening, the rival two.
  Both would look the same to a simple presence rule.

These matches hold neither exact within-bin position nor older history
fixed. Pauses recur as rivals. The counts measure support for the comparison.

| Date | Returns | With A start | Matched | Opening over state | Clicks over state | Opening over both | Second over both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 46 | 9 | 0 | +0.07642 | +0.09658 | +0.00270 | -0.00609 |
| 2014-04-24 | 23 | 0 | 0 | -0.02378 | -0.10069 | +0.02772 | +0.00724 |
| 2014-04-29 | 1 | 0 | 0 | -0.02024 | -0.01011 | +0.00088 | -0.00366 |
| 2015-03-02 | 378 | 134 | 12 | +0.05946 | +0.05529 | +0.00283 | +0.00052 |
| 2015-03-19 | 46 | 9 | 0 | +0.01136 | +0.00965 | +0.00761 | +0.00659 |
| 2015-03-26 | 179 | 35 | 2 | +0.02777 | +0.01742 | +0.00235 | -0.00701 |
| 2015-03-31 | 57 | 8 | 0 | +0.02010 | +0.02554 | +0.00552 | -0.01176 |
| 2015-04-01 | 4 | 1 | 0 | -0.03859 | -0.00820 | -0.07936 | +0.00069 |
| 2015-04-07 | 13 | 7 | 0 | +0.09935 | +0.11032 | +0.00217 | +0.00618 |
| 2015-04-10 | 65 | 13 | 0 | +0.03502 | +0.01621 | +0.00568 | +0.00829 |
| 2016-04-12 | 40 | 10 | 0 | +0.07651 | +0.04279 | +0.00604 | -0.00830 |
| 2016-04-24 | 2 | 1 | 0 | +0.05461 | +0.02249 | +0.00921 | -0.07173 |
| 2016-05-13 | 6 | 2 | 0 | +0.13446 | -0.05557 | +0.01597 | -0.03597 |

Giving dates equal weight reduces the last-second opening increment to
+.000716. April 1 has only four returns and a large loss. Omitting each
scored date without refitting leaves +.003245 to +.004737 pooled. Equal
date weighting after refitting without March 2 gives −.001510. Training
samples overlap and individuals may recur. A count of positive dates
cannot establish independent replication.

## Two checks after scoring

[Recorded after the primary score](../../experiments/opening-credit/challenge.md).
Keeping only nonwearer clicks in the added stream gave +.031243 over state
and a further +.004005 from the opening. The wearer's own earlier clicks
alone cannot explain the small increment. Excluding March 2 from training
and scoring gave +.018691 and +.003815 respectively.

With the fitted coefficients fixed, restoring the opening term after
muting it helped on seven dates. It raised the total by 82.71 nats across
229 returns with an opening and lowered it by 60.20 across 631 without.
The mean gain against this muted model was +.026180.

After refitting without March 2, restoring the term helped on eight of
12 dates. The gain was +42.90 nats across 95 returns with an opening and
−31.28 across 387 without, averaging +.024113 per return. The muted
model cannot adapt its other weights. The 12 positive dates in the
primary comparison come from two separately trained models.

## Scope and next test

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) provided
3,933 rows, with [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
for dates, from Gero and the Dominica Sperm Whale Project. The parent
flagged 457 possible copies, retaining 1,002 pauses and 959 returns.
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) and
[wear estimates](../../SOURCES.md#s1821w-wear-estimates) leave the same
860 returns in 98,058 candidate places as [#1810](../failed/earlier-state.md).
Clock exclusions remove 47, attachment and buffer screens 44, and
eight lack a rival. All 14 source dates were already examined.
The independent Decimal reconstruction and BFGS fit agreed on all
primary comparisons to within 0.00000014 nats per return.

Local roles can mix callers, echoes and shared clicks. Deleting marks
from the cut onward preserved the features at all actual returns given
the exported prefixes. A human marking the first click may have used
later sound. Missing marks cannot establish silence. The results leave
[shared activity](joining-summary.md) and preparation in the last
second open. They do not identify a listener or show an invitation.

For a new test, use continuous synchronized audio with independently
localized callers and movement. First count how often comparable click
patterns differ in whether they begin a new series, with the opening
classified from the prefix alone. If those contrasts span enough new
encounters, freeze the comparison before inspecting B's returns.
