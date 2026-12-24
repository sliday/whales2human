# Does one train's change in pulse shape predict a break in the other?

[T-1045](https://github.com/DenisSergeevitch/whales2human/pull/1045)
· @Waland2 with OpenAI Codex · 2026-12-23 · [T02](../current/shared-rhythm.md)
· [Plan](../../experiments/missed-click-plan.md)
· [Detector audit](../current/missed-click.md)
· [Replay](../../experiments/README.md#missed-clicks-on-the-bottom-array)

**Retire this forecast.** On 164 returns, the date-weighted Brier
loss rose from .147823 to .155760. The planned saving was at least
.002. The observed saving was **−.007937**, with a 95% date bootstrap
interval of −.018257 to +.002017. This fails the point target with
enough observations. The interval leaves uncertainty about the size
and even the sign of the effect in other encounters.

In [Rychen et al., S09](../../SOURCES.md#s09-whalesonic), A and B
are local trains identified by repeated differences in arrival time.
At B's fourth click plus 250 ms, predict whether B's next gap
will differ by more than 10% from its previous three-gap median.
The baseline uses B's regularity, signal strength and recent activity.
Raise its probability by .10 if A's last pulse shape changes more
than the variation among its three previous clicks. Use the first
tracked return within two seconds. There is no verified recipient.

## Why the flag looked useful

Breaks were more common after a flag (15/39) than without one
(36/125). The flag helped in 15 cases, hurt in 24 and left 125
forecasts alone. An average over all returns favors the flag.
The planned comparison gives each scoring date one vote.

| Weighting | Baseline | Add A's shape | Saving |
| --- | ---: | ---: | ---: |
| Each of 16 scoring dates equally | .147823 | .155760 | −.007937 |
| Each of 164 returns equally, exploratory | .206037 | .203049 | +.002988 |

Four dates improved, eight worsened and four tied. The six dates
with at least ten returns supplied 139 of 164 scores and gained
.005918 on average. The remaining ten supplied 25 and lost .016250.
This split is descriptive. Omitting any one date leaves a loss,
with savings from −.010466 to −.005133. Omitting 25 November,
the largest day at 45 returns, gives −.008747.

## What the controls rule out

- **Coverage passed.** Of 210 pairs issued in 86 files, 45 had no
  return and one was early. The plan required 40 scores, ten flags
  and three dates with at least ten scores. We had 164, 39 and six.
  Assigning all 46 unresolved outcomes first to no break and then
  to break bounded the saving across issued forecasts between
  −.008477 and −.005363.
- **The comparison failed.** B's own change scored .153330 and A's
  level .162145. A's profile beat only the latter. In 4,706 of
  10,000 within-file rotations including the observed flags, savings
  were at least as large. Required tail ≤.05. On the 73 returns
  with B already steady and A earlier on all three inputs, the
  saving was −.016890.
- **Missed peaks did not explain the loss.** Thirteen paired gaps
  reached 1.6 periods. Four shortened after single insertions.
  No fourth sensor corroborated any of them. All four lacked the
  flag, so both forecasts made the same prediction on those rows.
  Even accepting all four changes both losses equally, to .137414
  and .145351. The saving stays −.007937. The waveform-only rule
  made the same four changes. Its rotation tail was 4,293/10,000.
- **A second microphone group gave a different sign.** B3/B1/B2
  yielded 24 scores on six dates, six flags and no date with ten
  scores. Saving +.038519 (95% −.009815 to +.086852), with 225/243
  rotations as good. This underpowered check shares the recordings.

The [date and overlap checks](../../experiments/missed-click-audit.md)
include all zero yields and the exclusions for #411 and the early
run. The [original development comparison](../current/missed-click.md#what-changed-in-the-original-forecast)
remains available. Revisit a timing forecast on new identified
pairs with verified arrivals, a complete record of the recipient's
movement and an independently measured next click.
