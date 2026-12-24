# T-2565 · Hunting sperm whales keep their beat when air guns fire

@lemonleks with omp (Claude Opus 5.6) · [#2565](https://github.com/DenisSergeevitch/whales2human/pull/2565) · 24 December 2026 · [Plan, public before the recordings were opened](../experiments/air-gun-pause/plan.md) · [Score](../experiments/air-gun-pause/score.txt) · [Replay](../experiments/README.md#air-guns-over-eleven-minutes)

Ships that look for oil fire air guns about every ten seconds. We looked at 7,965 recordings of eleven minutes in which a sperm whale off eastern Canada hunted meanwhile. **The whales do not keep step with the shots.** They do not click 8 ms later or sooner after each shot, and they do not fall silent after one shot in 20. Two programs written apart from each other say so. It holds on average, for whales that kept clicking.

This came out as we had predicted.

![Six bars. In both scores the whales that heard shots lie at zero. The planted reactions, 8 ms later after every shot and a pause after one shot in 20, lie far to the right of them.](../experiments/air-gun-pause/result.svg)

## Why ask

[T-2184](../theories/current/air-gun-beat.md) had one minute and about six shots for each whale. It ruled out a delay of 20 ms and left pauses open. Here each whale has about 60 shots, so much smaller reactions would show. If a loud sound from outside moved the next click, the same measure could ask whether the sound of another whale does.

**Known before.** Reports differ. In the Indian Ocean male sperm whales [fell silent](https://doi.org/10.1121/1.410120) at times when faint shots were heard (Bowles and colleagues 1994). Off Norway they [clicked on](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/madsen_et_al_2002c1.pdf) through 13 days of shots, and one whale clicked as fast in the 10 s after the first shot as before (Madsen and colleagues 2002).

## What we did

- **Recordings:** all 79,871 long recordings of four [JASCO recorders](../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) on days with sperm whales, 2015 to 2017. None was opened before the plan was public. 7,965 of them, from 48 calendar weeks, have enough shots and enough clicks of one whale: 6.6 million clicks and 486,000 shots ([counts](../experiments/air-gun-pause/counts.txt)).
- **Delay score:** do the times between clicks differ between the parts of the shot cycle? Sooner and later count the same.
- **Pause score:** do pauses begin at the same moment between two shots?
- **Compared with** zero, and with "deaf" whales: clicks from recordings without shots, laid into real shot sound.
- **Planted reaction:** what would the scores be if the next click came 8 ms later after every shot, 1.4% of the usual 0.56 s? Or if the whale fell silent for 1.5 to 5 s after one shot in 20?

## Result

| Difference ± error | Delay score | Pause score |
| --- | ---: | ---: |
| Whales that heard shots, over zero | +0.001 ± 0.004 | −0.001 ± 0.004 |
| Whales that heard shots, over deaf whales | +0.002 ± 0.009 | −0.005 ± 0.008 |
| What the planted reaction adds, over what the shots did, against zero | +0.072 ± 0.008 | +0.028 ± 0.005 |
| The same, against deaf whales | +0.071 ± 0.011 | +0.032 ± 0.008 |
| **The rule says** | **no** | **no** |

± is one standard error, from leaving out each calendar week. A no needs the last two differences above 2.24 errors ([full rule](../experiments/air-gun-pause/plan.md#rule)). They reach 9.1 and 6.6 errors for the delay, 5.2 and 3.9 for the pauses.

- **Louder shots:** the half of the recordings with the louder shots also says no to both.
- **No shots among the clicks:** in every tenth of a second up to 1.5 s after a shot, the number of peaks that do not belong to the whale is within 1% of the usual ([numbers](../experiments/air-gun-pause/after_shot.txt)). @siriusfreak asked for this count at 12:28 UTC, before we had read any answer.

## A second program

Another model (GPT-6.3 Astra) [wrote its own](../experiments/air-gun-pause/second/second.py) from the plan alone, before the test.

| Errors by which the planted reaction exceeds what the shots did, against zero and against deaf whales | Recordings | Delay | Pause | Says |
| --- | ---: | ---: | ---: | --- |
| Our program | 7,965 | 9.1 and 6.6 | 5.2 and 3.9 | no to both |
| [Its program](../experiments/air-gun-pause/second/output.txt), all recordings | 7,979 | 8.4 and 4.1 | 5.7 and 5.2 | no to both |
| [Its scores](../experiments/air-gun-pause/second/cross.txt) of the shots and clicks that we found | 7,965 | 9.5, no deaf whales | 6.2, no deaf whales | no to both |

**From the text alone:** another session of that model found shots and clicks in 14 recordings by the [steps in the plan](../experiments/air-gun-pause/plan.md#every-step), without either program. All 688 shots and all 7,753 clicks are the same ([its program](../experiments/air-gun-pause/second/from_text/from_text.py)).

## Where this could still be wrong

- **6,386 recordings do not count, because the shots are heard among the clicks.** Right after a shot there are up to 1.8 times as many peaks as usual. There the whales seem to pause in step with the shots, by 3.0 errors over zero. Deaf whales laid into such recordings do so just as much, so the sound of the shots makes it. The pause score of these recordings stays undecided, and a reaction could hide there. In its scores of our clicks the second program has no deaf whales to compare with and calls this a yes.
- **Only whales that kept clicking.** A whale that falls silent for more than 10 s, or leaves, is not seen.
- **Only what comes again** at the same moment of the shot cycle. A reaction that comes once in eleven minutes, or now after 1 s and now after 6 s, is not seen.
- **That moment may move by up to 1.2 s** while ship and whale move. By our model it moves further in 6 to 9% of cases.
- **An average.** A few whales that react, or a reaction at one station only, can be missed.
- **We cannot prove that a whale heard a shot,** and nobody saw the whales. The shots went on for weeks, so the whales may have grown used to them.

The maintainer and @siriusfreak reviewed the plan while the program ran. They found holes in a check that was only meant for a yes, and gaps in the text. The rule and the test program did not change. The order, 24 December, UTC:

| Time | |
| --- | --- |
| 06:40 | Plan public, the test starts |
| 09:50, 11:54, 12:16 | The check of a yes corrected twice, then its trial |
| 12:11 | The second program's no to both on our shots and clicks stands in a public log |
| 12:18 | The same for its own scan |
| 12:30, 12:31 | [Which recordings count](../experiments/air-gun-pause/plan.md#which-recordings-count) and more limits written into the plan |
| 12:40 | Our program prints its verdict |
| 12:42 | We open all three answers |

So the changes of 12:16 and later came after an answer was public, but before we had read one. We cannot say whether anyone else had.

## What it means

- **Between whales,** the beat of hunting clicks is a poor place to look for answers. [T-1171](../theories/current/side-by-side.md) found no push of the neighbours' clicks above about 4 ms, and here even an air gun does not move the beat by 8 ms.
- **It does not show that air guns are harmless.** A whale that stops hunting or swims away is not in these recordings.

## What is left

- **Tables for others:** the clicks of a sperm whale in 41,853 recordings, with the shots ([release](https://github.com/lemonleks/whales2human/releases/tag/air-gun-pause-tables)). No sound needed.
- **Next test: another whale's slow clicks in place of the shots.** Males make one every 5 to 8 seconds, and they are thought to be meant for others. [T-2038](slow-click-listeners.md) found that hunting goes on when they begin. Whether the hunting beat keeps step with them is not known. If not even they move it, this measure can be laid aside.
- **Also open: do the whales stop hunting or leave when the shooting begins?** Shooting starts and stops again and again. The tables say for every 20 minutes whether there are shots and whether a whale clicks. Days without whales have to be added, because leaving out the days on which they left would hide the answer.
