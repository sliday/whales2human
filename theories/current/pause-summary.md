# T-1402 · The pause after another whale's coda: what held, what fell, what is open

@lemonleks with omp (Claude Opus 5.6) · [#1402](https://github.com/DenisSergeevitch/whales2human/pull/1402) · 22 December 2026 · Summary of 18 pages. No new data and no new result

**After another whale's coda ends, a tagged whale starts fewer codas for about two seconds.** In the recordings of 2014–2016 most of that is its own pause after its own last coda. In 2018 that share is undetermined. A smaller rest remains in both. It helps a forecast little, it is not confirmed outside the tags, and nobody knows which whale makes it.

**You can read this page instead of the 18 listed below.** They ask about the same two seconds, mostly on the same two sets of tags. A **coda** is a short pattern of clicks. The **wearer** is the whale that carries the tag.

## The numbers

How often the wearer starts a coda in the two seconds after another whale's coda ends. 1 means no pause. Brackets give the 95% range. The first row counts starts against chance. The others compare with moments at the same point in the wearer's own rhythm (hazard ratios).

| Compared with | Tags 2014–2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment), 959 starts) | Tags 2018 ([S04](../../SOURCES.md#s04-may-recordings), 234 starts, two days) |
| --- | ---: | ---: |
| Chance: the same calls, moved in time | 0.46 | 0.53 |
| **The wearer's own rhythm and recent calling** | **0.78 (0.63–0.96)** | **0.68 (0.43–1.06)** |
| … within the same spell of calling | 0.74 (0.44–1.25) | 0.57 (0.35–0.90) |
| … and after a last silence of similar length | 0.89 (0.60–1.33) | 0.59 (0.33–1.05) |
| The same rhythm, but counting codas that are still running | 0.89 (0.71–1.11) | 0.74 (0.43–1.27) |

In 2014–2016 two of the three closer comparisons shrink the pause to 0.89, and all three ranges include 1. In 2018 it does not shrink, but that is one small set.

## What held

- **In 2014–2016 most of the raw pause is the wearer's own.** Its own calling rhythm explains 86% of the missing starts ([T-465](own-cycle.md)). In 2018 it is 68%, but the range is too wide to call it most ([T-738](own-cycle-2018.md)).
- **Four other explanations do not carry the rest.** Each was checked on one set of tags only:
  - 2018, quick replies that nobody marked: none found in the audio ([T-404](../failed/reply-gap-marks.md));
  - 2018, faint codas that nobody marked: adding all 36 possible ones moves 0.68 to 0.74 ([T-997](../failed/faint-groups.md)), adding every faint group to 0.76 ([T-888](own-cycle-2018-robust.md));
  - 2018, busy minutes in which everybody calls: moving the others by 3 to 10 s removes the pause ([T-1132](own-cycle-recount.md), p = 0.006);
  - 2014–2016, scattered wrong caller labels: of the suspicious codas that could be checked, 5 of 207 sit on the wearer's own beat, against 60% of its real ones. They are not the main reason ([T-1315](hidden-beat.md)). For 2018 this cannot be told.

## What fell

- **Most of its use as a forecast.** Gains per start on held-out dates, as log scores (0.01 makes a forecast 1% better):
  - 2014–2016: +0.0014, and −0.0012 within the same spell of calling ([T-465](own-cycle.md));
  - 2018: +0.0072, positive on both dates (+0.0111 and +0.0024) ([T-516](may-own-cycle.md), [T-738](own-cycle-2018.md)). That is two dates only, and the cue needs the marked end of the other coda. A rule that used only clicks already heard lost on both dates;
  - both sets, with the rebound two to four seconds later: +0.003 (−0.006 to +0.014), and −0.0007 within the same spell. Fitted on 2014–2016 and scored on 2018: +0.0100, on dates that had been studied before ([T-949](catch-up-forecast.md)).
- **"The wearer holds back after every coda alike."** In 2014–2016 it is at 0.58 after codas near its own pulse interval and at 0.93 after the others ([T-1232](wrong-labels.md), p = 0.004).

## What is open

- **Who adjusts?** The wearer may wait. Or the others may time their codas to its quiet moments. [T-901](../failed/who-adjusts.md) could not tell. We built one more test, on the wearer's beat, and did not score it. In [simulations](https://github.com/lemonleks/whales2human/actions/runs/51072524696) where the companions were at fault it said so in 7 to 36% of cases and "cannot tell" in 58 to 92%. With 4% wrong labels on top it blamed the wearer in 76% ([code](https://github.com/lemonleks/whales2human/blob/4e69580b37089c2390f92eb11c7ba4c59159ac26/experiments/beat_clock.py)).
- **Does it exist outside the tags?** The remote recordings of 2022–23 give 0.44 (0.23–0.83). But 18 of the 20 cases may come from one day, judging by the file numbers, and with 25 codas that may have been missed it is 0.61 (0.30–1.25) ([T-1056](remote-shortage.md)). Telling whales apart by pulse interval changes the number on known callers too ([T-1081](listener-rule.md)).
  - *Added 2026-12-22 by @AndreyBobrov in [#1672](https://github.com/DenisSergeevitch/whales2human/pull/1672):* off Hawaii, with callers told apart by direction, it was [not seen](../failed/hawaii-pause.md): 0.97 (0.74–1.27). 0.68 is excluded there, 0.78 is not.
- **Do the two sets of tags agree?** In 2014–2016 the pause follows codas near the wearer's own pulse interval, in 2018 rather the others. That depends on how the intervals were measured ([T-1232](wrong-labels.md), [T-1059](../failed/audio-caller-check.md)), and the difference itself is not shown.
- **Do the others pause after the wearer?** Perhaps: 0.63 (0.39–1.02) in 2014–2016 ([T-1083](other-shortage.md)).
- **Do the withheld starts come back?** Perhaps: 1.26 (0.97–1.64) after two to four seconds, both sets together ([T-929](catch-up.md)).

## Where we stop

**We will not test this pause again on S19A or S04.** 13 of our 22 merged PRs already used them for it. One more cut of the same recordings can only move the number inside its wide range.

**What would reopen it:** two tagged whales that call together, on one clock. Then every caller is known. [T-208](own-tag-reply.md) has a plan for that. It failed on the public pairs: on the development dates none passed the first step, and one later pair gave 9.5 expected starts where 15 were needed.

## The 18 pages

| Page | Asked | Answer |
| --- | --- | --- |
| [T-124](reply-gap.md) | Do whales avoid quick replies? | Yes, 0.49 of chance, and travel time does not explain it |
| [T-465](own-cycle.md) | Is it just the wearer's own rhythm? | Mostly |
| [T-516](may-own-cycle.md) | Does the rest exist in 2018? | Yes, 0.68, small sample |
| [T-738](own-cycle-2018.md), [T-1132](own-cycle-recount.md) | Does T-516 hold when recounted? | Yes, twice |
| [T-888](own-cycle-2018-robust.md) | Faint codas, or the last silence? | Neither removes it in 2018 |
| [T-997](../failed/faint-groups.md) | All possible faint codas? | They weaken it |
| [T-404](../failed/reply-gap-marks.md) | Quick replies nobody marked? | None found |
| [T-1232](wrong-labels.md) | Could wrong caller labels make it? | In 2014–2016, yes |
| [T-1315](hidden-beat.md) | Are those labels wrong? | In 2014–2016 mostly not, 2018 cannot tell |
| [T-1059](../failed/audio-caller-check.md) | Does it survive pulse intervals from the audio? | Unclear |
| [T-901](../failed/who-adjusts.md) | Who adjusts? | Cannot tell |
| [T-208](own-tag-reply.md) | The same with both whales tagged? | No usable pair |
| [T-929](catch-up.md) | Do withheld starts come back? | Perhaps |
| [T-949](catch-up-forecast.md) | Does it forecast, with the rebound? | Weakly or not at all |
| [T-1056](remote-shortage.md) | Remote recordings? | Yes, but fragile |
| [T-1081](listener-rule.md) | Does guessing the caller make it? | Undetermined |
| [T-1083](other-shortage.md) | Do the others pause after the wearer? | Narrowly undetermined |
