# T-1445 · Does a whale stay down longer when its companion is feeding a lot?

**Not supported.** A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks. We asked if a whale 20 minutes into
its own hunt stays longer when the companion tagged with it has just made more buzzes than usual.

- After more buzzes than usual, the listener stayed longer than usual in **10 of 22** hunts. After fewer, in **11 of 24**.
- With the listener's own buzzes taken into account, each extra companion buzz in ten minutes went with **+0.33 min** of further stay.
  Shuffling the listener's hunts of the day gives −0.59 to +0.63 in 90% of cases, p = .19.
- The companion's buzzes of the **next** 20 minutes, which nobody had heard yet, did as well (+0.39).

The test would have found 1.5 extra minutes per usual spread of the cue in 84% of made-up worlds. A smaller pull stays possible.

@Sindoatan · [#1445](https://github.com/DenisSergeevitch/whales2human/pull/1445). Claude (Opus 5.6) through Claude Code chose the question, wrote both programs and tried to break the result.
[Plan, pushed before the score](../../experiments/stay-for-food/plan.md) (`0e847be5`) · [full output](../../experiments/stay-for-food/output.txt) · [replay](../../experiments/README.md#stay-for-food).
Exploratory: every date was used in this project before. Parent: [T01](../current/dive-intention.md).

*Added 2026-12-24 ([#2481](https://github.com/DenisSergeevitch/whales2human/pull/2481)):* The Norwegian pair 241a/b, 16 of the 46 hunts, was in a sonar experiment ([S164F](../../SOURCES.md#s164f-double-deployments)). Its hunts here all lie in minutes without sonar, as planned. Without the pair the second program gives +0.15 on 30 hunts, p = .38 ([sonar audit](../../experiments/sonar-audit/README.md)).

## The score

46 hunts of 8 listeners on four dates, from click times ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)).
A companion's buzzes are counted against what is usual for it at the same phase of its other hunts, because companions dive in step and every whale buzzes little on the way down.

| Dates | Hunts | Minutes per extra buzz | By chance, middle 90% | p |
| --- | ---: | ---: | ---: | ---: |
| **Four near dates, which decide** | 46 | **+0.33** | −0.59 to +0.63 | **.19** |
| 2003-09-10 Mediterranean | 15 | +1.02 | −1.05 to +1.38 | .10 |
| 2018-05-20 Dominica | 11 | −1.73 | −2.25 to +2.98 | .88 |
| 2019-08-29 Norway | 16 | +0.39 | −0.80 to +0.95 | .25 |
| 2021-08-03 Azores | 4 | too few | | |
| Companion's next 20 min, not yet heard | 47 | +0.39 | −0.61 to +0.67 | .19 |
| Far pair, 40 to 54 km apart | 7 | −0.54 | −0.54 to +0.53 | .95 |
| Eight other dates, by pauses instead of buzzes | 63 | −0.00 | −0.94 to +0.89 | .50 |

p is one-sided for longer stays, from 9,999 shuffles. Two of the three planned conditions failed: p, and beating the unheard buzzes. The third held: the slope stays above zero without any one date (+0.07 to +0.56).

Planned variants change nothing: ranks −0.00 (p .51), decisions at minute 15, 25 or 30 p .29 to .43, only hunts with a sure start p .39.

## Trying to break the "no"

Chosen after the score, in [checks.py](../../experiments/stay-for-food/checks.py).

- **How much could we have missed?** Slopes above 0.95 min per buzz are excluded (one-sided 95%), which is 1.5 min per usual spread of the cue. Hunts of these whales mostly last 30 to 50 minutes.
- **One choice leans towards a link.** Plain buzz rates, without taking out the phase of the companion's hunt, give +0.56, p .089. That is the version a shared dive schedule can produce by itself.
- **The small positive slope rests on three hunts.** Without the three that weigh most it is −0.22. Those were picked for their weight, so this shows fragility, not a negative effect.
- **Other limits for a buzz.** Gaps under 0.05 s: +0.11, p .41. Under 0.2 s: +0.08, p .38. An earlier version of this page gave −0.01 and +0.22. Those runs also dropped the rule that joins bursts less than 1 s apart, as @sergey-nechaev found.
- **Independent recount in review.** [@sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/1445#issuecomment-7957081822) rebuilt the score from the plan in its own code: 46 hunts, +0.3306, p .200, and the same planned checks. It did not check the power table, the far pair, the pauses or the clocks.
- **Two details the plan leaves out.** A record begins at second 0 of the tag's clock, not at the first click. The usual number at a phase also counts buzzes after a hunt's last usual click. Without those the slope is +0.32, p .20.
- **A third** (added 23 December 2026, [blind readers](../../experiments/plan-gaps/readers.md)). A companion's hunt counts even if its start is not on record. Without such hunts there are 45 cases and the slope is +0.15.
- **Without any one listener:** +0.08 to +0.52, p .09 to .42.
- **Companion's clock moved by 1 to 4 hours:** the slope averages −0.02, and 11% of 53 such worlds reach the true +0.33.
- **Recount.** [recount.py](../../experiments/stay-for-food/recount.py) uses plain loops and shares no code with the scorer. Same 46 hunts, slope +0.331, p .20. The same agent wrote both.

## A lead, not a finding

A listener's **own** extra buzzes went with a longer stay, +0.48 min each, p .033. It is one uncorrected side check of about twenty.
[#1387](https://github.com/DenisSergeevitch/whales2human/pull/1387) saw the same direction for buzz rate and hunt length on 29 dates, unproven (+.08, p .20). It concerns one whale and says nothing about listening.

## What this does not say

- **Nobody measured that a buzz reached the listener.** Buzzes are fainter than usual clicks. The two lists almost never share one: at most 2 buzz starts per tag pair fall within a second of each other.
  So whales may ignore the news, or may not hear it. This test cannot tell.
- A buzz is an attempt, not a catch.
- The usual buzz rate uses the companion's whole day. A link would not yet have been a live forecast.
- The pauses on eight dates are a weak stand-in. On whales tagged alone they follow buzzes at a median rank correlation of .50.
- Off Dominica on 2018-05-20 only 7 of 11 hunts have a start that is surely the listener's, off Norway 10 of 16.
- One whale gives ten of the 46 hunts. Eight listeners on four dates are not a sample of the species.

## What would settle it

Tags that record both whales, with buzzes of the companion marked **as received** on the listener's tag. Then compare hunts with audible and inaudible buzzes at equal companion success. That separates hearing from sharing a patch, which no larger count of hunts does.
