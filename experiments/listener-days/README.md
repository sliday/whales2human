# T-1331 · How many recording days would a listener test need?

**Many more than two or three.** Suppose one call in five made the listener briefly move much more. A simple test would need 11 to 18 independent days when it scores every call. It does better with calls that follow 21 silent seconds. Then **12 days with at least 10 such calls each, or 19 days with at least 5**, give about an 80% chance. Three days show such a reaction about 20% of the time at best.

This is a design calculation for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). It does not show that whales react, or that they do not. No real response was scored.

[Plan](plan.md), frozen in [`0218bab`](https://github.com/boris-timofeenko/whales2human/commit/0218bab4d16936e33b0dd0d2178c4cd6c3c6e6bc) before any power was computed · [Output](results/) · **[Corrected after review](#corrected-after-review).** The first version said 6 or 7 days, which was too few.

## Why bunched calls cost so much

Calls come in bouts, a few seconds apart. We compare 10 s after a call with 10 s before it. If the whale reacts to one call, that reaction also fills the "before" window of the next call and hides part of the effect. A call after a silence has a clean "before".

This holds for a reaction that fades. A lasting change, such as a new course, stays visible, and then it helps to use every call.

## What to ask a partner for

Days needed for an 80% chance to notice a rise in **Effort**, the rate of body rotation, after one call in five. A silence means that no coda was marked in the 21 s before, neither from another whale nor from the wearer.

| Calls after a silence, scored per day | Days, if every day shows the reaction | Days, if half of them do | Dates behind the figure |
| ---: | ---: | ---: | ---: |
| 5, chosen at random | **15–19** | 28 | 9 |
| 10, chosen at random | **10–12** | 20 | 5 |
| All there are, median 14 | 10–11 | 19 | 9 |

**Ask for one of two pairs: 12 days with at least 10 such calls, or 19 days with at least 5**, always with continuous movement around them. The two numbers of a pair belong together. Ten days with five calls each have only about 50% power. The figure for 10 calls rests on five dates and is the less certain one.

**Expect to record more days than that.** At their true times only 7 of our 14 dates have 5 calls after a silence, and 4 have 10. Moved calls meet slightly more silences, so 9 and 5 dates enter the calculation. With animals like these, either pair means about 40 days of recording.

"Calls" are codas of other whales marked on a tag. They are counted per tag, so a call heard on two tags counts twice.

### All readings

**Any figure above 14 is an extrapolation** that draws again from the same 14 dates or fewer. Ranges cover both programs and several random seeds. Single numbers come from one run of `power.py`.

| Reaction | Calls scored | 1 call in 10 | 1 in 5 | 1 in 3 |
| --- | --- | ---: | ---: | ---: |
| **Effort**, a brief rise in body rotation | All | 32–64 | 11–18 | 7–10 |
| | All after a silence | 31–37 | 10–11 | 5–7 |
| | 10 a day after a silence | 23–37 | 10–12 | 6–7 |
| | 5 a day after a silence | 48–68 | 15–19 | 8–9 |
| | First 40 of a date | 84 | 23 | 12 |
| | First 10 of a date | 187 | 53 | 25 |
| **Turn**, a lasting change of course | All | 14–18 | **7** | 5–6 |
| | First 40 of a date | 42 | 12 | 6 |
| | First 10 of a date | 200 | 41 | 17 |

Turn gains nothing from silence: it needs 15 to 16 days there, and its false alarms rise to between 7 and 9%, partly above our limit.

## Which reaction to measure

| Reaction | False alarms at 14 days, all calls | Second program | Usable? |
| --- | ---: | ---: | --- |
| Effort | 4.1% | 4.4 to 6.3% | Yes |
| Turn | 5.1% | 4.9 to 7.9% | Yes, with all calls |
| Dive speed | 5.0% | 8.3 to 10.7% | No. The second program raises too many false alarms, and the need is far above 14 days |
| Voice | 9.4% | 9.6 to 19% | No, too many false alarms |

Voice, meaning the wearer starts a coda within 10 s, fails the guard we set in advance. A test of replies on shifted or matched moments can raise false alarms by itself. With calls after a silence it reaches about 50%, because the choice of calls already depends on when the wearer last called. We did not find the cause for all calls.

## Result against the plan

| Prediction | Observed after the correction | |
| --- | --- | --- |
| P1. One call in 10 is out of reach with today's 14 dates | Effort has 32% power at 14 dates and Turn 71%. Some runs of the second program put Turn at 14 days | Held, close to the limit for Turn |
| P2. One call in 3 is within reach | Effort needs 10 days and Turn 5 | Held |
| P3. Movement needs fewer days than Voice | Voice is uncalibrated | Cannot be judged |
| P4. Using all calls instead of the first 10 saves less than half of the days | Turn falls from 41 to 7, Effort from 53 to 18 | **Failed** |

The two programs share no code. At one call in five they agree within the planned 25% for Turn on all calls and for Effort after a silence. For Effort on all calls they give 16 to 18 and 11 to 17 days, so read that cell as a range. At one call in ten they scatter widely. Without 2 March 2015, the date with the most calls, Effort needs 16 days with all calls and 11 after a silence.

## Corrected after review

[@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/1331) found that both programs added a separate reaction to each call's score. That ignored the overlap of windows, and the agreement of the programs could not reveal it. Reactions are now written into the movement record itself, before any window is computed, and matched moments see them too.

| Effort, 1 call in 5 | First version | Now |
| --- | ---: | ---: |
| All calls | 6 days | 11–18 |
| First 40 | 9 | 23 |
| First 10 | 26 | 53 |

The earlier advice of 9 days with 40 calls has 39% power, not 80%. Scoring only calls after a silence was added after the review and was not in the plan.

The second review found two faults in that addition. The advice paired 10 days with a minimum of 5 calls, though the 10 days came from dates with a median of 16. And a silence ignored the wearer's own codas: of 163 calls counted as quiet, the wearer had called within 21 s before 67. Those calls are now out, which leaves 96, and the number of calls and days are computed as pairs.

## Limits

- **These are still lower bounds.** The planted reaction has a known direction and moment and reaches the top tenth of the animal's own movement. A weaker, later or varied reaction needs more days.
- Effort is planted as a rise that ends after 10 s and Turn as a step that stays. A real reaction may lie between them.
- **A day is not a new group.** The 14 dates come from a few Dominica social units and some whales recur.
- The noise comes from calls moved by 30 to 600 s. If a real reaction exists, a little of it remains in that noise.
- A silence means no marked coda from any whale, the wearer included. Annotation is partial, so some silent seconds were not silent.
- The result does not transfer to males in Norway or the Azores.
- All dates are spent. Nothing here tests a biological claim.

**If the calls were played, not natural.** [T-2663](../../theories/current/playback-size.md) works out the same kind of numbers for codas played at chosen moments with a noise as control. Nothing was played.

**Next decisive step.** Before accepting a recording, count the calls of other whales that follow 21 s without any coda. Freeze one test of Effort on those calls and reserve one of the two pairs above.

## Repeat it

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Place the [S19A](../../SOURCES.md#s19a-retagged-deployment) table and the 23 [S06](../../SOURCES.md#s06-depth-and-posture) tag files in a folder `D` outside the checkout. The [Chorus before a dive](../README.md#chorus-before-a-dive) section has the download commands.

```sh
python3 -I experiments/listener-days/power.py "$D/retagged/codas.csv" "$D/S06"
python3 -I experiments/listener-days/power.py "$D/retagged/codas.csv" "$D/S06" --quiet
python3 -I experiments/listener-days/power.py "$D/retagged/codas.csv" "$D/S06" --quiet --pick 5
python3 -I experiments/listener-days/power.py "$D/retagged/codas.csv" "$D/S06" --quiet --pick 10
python3 -I experiments/listener-days/power.py "$D/retagged/codas.csv" "$D/S06" --first 40
python3 -I experiments/listener-days/power.py "$D/retagged/codas.csv" "$D/S06" --drop 2015-03-02
python3 -I experiments/listener-days/check.py "$D/retagged/codas.csv" "$D/S06"
```

Expect Effort `N80` at one call in five of 18, 10, 18, 11, 23 and 16 for the first six commands. Add `--seed N` to `power.py`, or a number after the folder to `check.py`, for the [other runs](results/seeds.txt). Each takes one to two minutes.
