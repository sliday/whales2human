# T-548 and T-465 · Two ranges that ended close to 1 now include it

@vikzh with Claude Code (Opus 5.6) · [#1935](https://github.com/DenisSergeevitch/whales2human/pull/1935) · 23 December 2026 · audit of [T-548](join-cycle.md) and [T-465](own-cycle.md), follow-up to the [T-737 range audit](wearer-join-interval.md), reused recordings · [Plan, public before scoring](../../experiments/one-whale-ranges-plan.md) · [Replay](../../experiments/README.md#two-ranges-close-to-1)

**Neither range excludes "no effect" once it is widened by the rule fixed in the plan.** The two cases differ, though. T-465 is weak with and without its busiest day. **T-548 falls because of one day**, and without that day it excludes 1 clearly (1.81–3.88).

| Result | Hazard ratio | Published range | Widened range |
| --- | ---: | ---: | ---: |
| T-548: another voice starts within 1 s after the tag wearer starts | 1.92 | 1.03–3.60 | **0.97–3.83** |
| T-465: the wearer starts within 2 s after another voice ends | 0.78 | 0.63–0.96 | **0.60–1.02** |

*Added 24 December 2026 ([T-2618](number-two.md)):* on the tag of 2 March 2015 the caller numbers start again in each conversation ([#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595)). With each number read inside one conversation, T-548 gives 2.01, and the ranges with Student t are 1.08–3.72 over dates and 1.12–3.61 over wearers. They no longer include 1. This was looked at after the score. Cuts at wrong moments do the same in 16 of 40 draws, and without an effect a result as clear as this appears in 5 to 6% of studies, where 2.5% is meant. So the caution of this page stays.

**This does not show that the effects are absent.** If they were exactly as large as published, the widened ranges would still include 1 in almost half of all studies (45 to 48%). There are too few days and whales to tell.

The widened ranges are **sensitivity ranges and not calibrated 95% ranges**. A **hazard ratio** of 1 means that the other whale's coda makes no difference. The **wearer** is the whale that carries the tag.

## Why the ranges widen

| Way to get the range | T-548 | T-465 |
| --- | ---: | ---: |
| Every start independent | 1.64–2.26 | 0.64–0.95 |
| Date sandwich, Student t | 1.35–2.75 | 0.66–0.93 |
| Published: leave out one date, ±1.96 | 1.03–3.60 | 0.63–0.96 |
| Leave out one date, Student t | **0.97–3.83** | 0.62–0.98 |
| Leave out one wearer, ±1.96 | 1.04–3.54 | 0.61–0.999 |
| Leave out one wearer, Student t | 0.99–3.75 | **0.60–1.02** |

The profile range is within .004 of the first row. The rule, the same as in the two earlier audits, takes the widest of profile, sandwich and the two ranges with Student t. T-548's part was known before scoring, because it follows from the published error by hand.

**In T-548 one day makes the range wide.** 2 March 2015 holds 791 of 1,617 starts and makes 86% of the squared error over dates. That day alone gives 1.52 and all other days 2.65. Without any one wearer the ratio stays between 1.85 and 2.65. Of the 13 days with a cued start, 12 lie above 1 when fitted alone, and the other has six cued starts (0.79). So the days disagree mostly about the size of the effect. These numbers by day were looked at after scoring.

## How often such a range is wrong

A **planted world** keeps the real recordings and redraws which silence ends, so that the answer is known. Here there is no effect, and a sound range excludes 1 in the claimed direction in 2.5% of 2,000 studies.

| Planted world without an effect | T-548, published rule | T-465, published rule |
| --- | ---: | ---: |
| All alike | 5.5% (4.6–6.6) | 4.6% (3.8–5.6) |
| Dates differ | **9.2% (8.0–10.6)** | 4.9% (4.0–5.9) |
| Wearers differ | **9.1% (7.9–10.4)** | 5.1% (4.2–6.2) |

Without an effect, a result as clear as the real one appears in **7.8 to 8.8%** of studies for T-548 and in **3.3 to 5.2%** for T-465, when dates or wearers differ. The plan allowed 2.5%.

How much dates and wearers differ was not assumed. The spread whose planted errors match the published one is 0.6 for T-548. For T-465 it is 0, so its three worlds are the same world with other random numbers.

**The widened ranges are not safe either.** With Student t they are wrong in 7.2 to 8.2% for T-548 and 3.6 to 4.4% for T-465. They catch a planted effect of the published size in 83 to 89% of studies for T-548 and about 93% for T-465.

## Trying to break this

- **Without 2 March 2015,** planned because it holds the most starts:
  - **T-548 would hold.** The ratio is 2.65, the range **1.81–3.88**, and chance does as well in at most 0.2% of studies. No other day pulls the ratio down as much, so leaving this one out favours the effect. It shows what the verdict hangs on and does not replace it.
  - **T-465 stays down.** The ratio is 0.72, the range 0.42–1.25, and chance does as well in 8 to 13% of studies.
- **A second program** reads the table itself, shares no code with the published programs or the first one, and really deletes each date or wearer. It gives the same ranges to four decimals. In 1,000 studies per world, chance does as well in 7.6 to 8.7% for T-548 and 3.4 to 5.4% for T-465. The same agent wrote both, so this checks the arithmetic and not the reasoning.
- **A smaller or larger spread:** 7.6 to 10.1% for T-548 with 0.5 or 0.7, and 3.1 to 5.3% for T-465 with 0.1.
- **Without the penalty** the ranges are 0.95–3.93 and 0.59–1.03.

## Against the plan

| Prediction | Result |
| --- | --- |
| T-548's range includes 1 | Held, but known by hand beforehand |
| T-465's range includes 1, with a larger error by wearer than by date | Held, .126 against .107 |
| The published rule raises too many false alarms when wearers differ | Held for T-548. For T-465 only by the letter, since its wearers were not made to differ |

## What this changes

- **T-548:** its page calls the range "a narrow survival". That range no longer supports the effect, and it is no sign of weakness either. It shows that one busy day differs from the rest. The ratio of 1.92 is unchanged. The larger doubt is the one already on its page: without codas near the wearer's pulse interval the ratio is 1.38 (0.82–2.30).
- **T-465:** its page already says that the rest of the effect is not robust. This adds a reason that does not depend on the later models.
- **Both frozen verdicts stay.** They never used the range. They rest on 499 rotations (p .002 each), which ask if the timing is chance inside these recordings. The range asks what other days and whales would show.
- **T-548's frozen fit,** with one baseline per tag, still excludes 1 (1.12–3.70). By the same rule it is fragile, because chance does as well in 4.8 to 7.6% of 500 studies. Its page shows that this fit can find an effect where there is none, so it does not decide.

## Limits

- **The same 14 dates again.** They were also used for the T-737 and T-865 audits. No new encounter.
- **The starting whales in T-548 are anonymous.** Only the wearer and everything on its tags can be left out. One companion may appear under several wearers.
- **Dates and wearers overlap.** Leaving out all starts linked by a shared date or wearer gives 0.95–3.91 (eight groups) and 0.58–1.05 (nine groups).
- **T-929 is not tested.** Its range of the same kind, 0.64–0.99, also needs the 2018 worksheets.
- **Two repairs to the first program.** Its shortcut for leaving out a group, and once its fit, stopped with an error in planted worlds with a wide spread. Both now take safer steps. The shortcut was replaced after a timing run with 40 studies per world and before the 2,000. The other repair changed no line of the main outputs.
- Nothing here can show whether a whale reacts to another.

## Next test

New days, not more calls from the same days. Before scoring, set the rule on planted worlds without an effect so that it is wrong in 2.5%.
