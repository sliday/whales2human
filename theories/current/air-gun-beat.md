# T-2184 · Does an air-gun shot move a hunting sperm whale's next click?

@lemonleks with omp (Claude Opus 5.6) · [#2184](https://github.com/DenisSergeevitch/whales2human/pull/2184) · 23 December 2026 · [Plan, public before the recordings were opened](../../experiments/air-gun-beat/plan.md) · [Score](../../experiments/air-gun-beat/score.txt) · [Replay](../../experiments/README.md#air-guns-and-the-next-click)

**No reaction found. By the rule fixed in advance the test is still undecided.** We looked at 3,217 recordings of about a minute in which a sperm whale off eastern Canada hunted while a ship fired air guns about every ten seconds. The test rules out that the next click comes 20 ms later after every shot. Whether whales pause after one shot in ten stayed open here. [T-2565](../../discoveries/air-guns.md) has since answered it: no.

**After the verdict we looked at 8,865 more recordings, and they say no to both, in two programs.** Our own check for shots among the clicks had left them out. It turned out to fire on loud clicks also where no regular shots are heard. This look was not planned, so it is a strong hint and not the result.

![Time between clicks during one minute. The dots stay near 0.7 seconds for 35 seconds, step down to 0.4 seconds and rise again. Six lines mark the air-gun shots, and the dots do not move with them.](../../experiments/air-gun-beat/beat.svg)

This is the recording whose delay score is the middle one of all. The step at 36 s may be a second whale.

## Why ask

Many tests here ask whether one whale's sound changes another's next move, and none has held. For hunting clicks, [T-1171](side-by-side.md) puts the push of one whale on another's next click below about 4 ms, if every whale heard pushes at once and the sound takes almost no extra time ([#2549](https://github.com/DenisSergeevitch/whales2human/pull/2549)). But nobody had shown that any sound from outside can move that click. An air gun is loud, its time is known, and the whale does not choose it.

## What we did

- **Recordings:** all 75,537 recordings of 64 s from four [JASCO recorders](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada) on days with sperm whales, 2015 to 2017. None was opened before the plan was public. A program found the shots and the clicks of one whale. 3,217 recordings on 533 station days have both, with 253,510 clicks and 17,950 shots.
- **Delay score:** does the time between clicks change in step with the shots?
- **Pause score:** do pauses begin at the same moment between two shots?
- **Compared with** "deaf" whales, whose clicks from recordings without shots are laid into real shot sound, and with other whales under the same shots.
- **Planted reaction:** what would the scores be if the next click came 20 ms later after every shot, or if the whale paused after one shot in ten? 20 ms is 3.5% of the usual 0.57 s.

## Result

| Difference ± error | Delay score | Pause score |
| --- | ---: | ---: |
| Whales that heard shots, over deaf whales | −0.036 ± 0.028 | +0.008 ± 0.039 |
| Whales that heard shots, over other whales with the same shots | −0.016 ± 0.028 | +0.029 ± 0.033 |
| What the planted reaction adds, over what the shots did | +0.129 ± 0.031 | +0.081 ± 0.047 |
| Deaf whales with the planted reaction, over whales that heard shots | +0.123 ± 0.028 | +0.142 ± 0.036 |
| **The rule says** | **no** | **undecided** |

± is one standard error. With enough data, a yes needs the first two rows above 2.24 errors and the first one positive at most stations. A no needs the last two rows above 2.24 errors. The pause score misses one of them (1.7 errors). One yes makes the whole test a yes. It says no only if both scores do ([full rule](../../experiments/air-gun-beat/plan.md#rule)).

- **How small?** By the first condition of the no alone, a delay of 15 ms is ruled out too, one of 10 ms is not. Pauses after one shot in five are ruled out, after one in ten not ([all sizes](../../experiments/air-gun-beat/limits.txt)).
- **No part stands out.** At all four stations the delay score is below that of the deaf whales. Sorted by the loudness of the shots or by the time between them, no third of the recordings reaches 2.24 errors.

## A second program

Another model (GPT-6.3 Astra, begun by GPT-6.2) [wrote its own](../../experiments/air-gun-beat/second/second.py) from the plan alone and fixed it before the data.

| | Recordings with shots and a whale | Delay | Pause | Together |
| --- | ---: | --- | --- | --- |
| Our program, all recordings | 3,217 | no | undecided | undecided |
| Its program, first recording of every hour | 997 | undecided | undecided | undecided |
| Its score on the shots and clicks that we found | 3,217 | no | undecided | undecided |

The third row was run twice. My hand-over text had made it leave out 7,710 of the 14,880 whales without shots, mostly loud ones, against the plan. [That run](../../experiments/air-gun-beat/second/cross-output-first.txt) said delay undecided (2.1 errors) and pause no (2.3). We found the mistake after seeing its numbers. No run shows a reaction.

The two programs agree about shots in 98% of the recordings. Where both looked for a whale, they agree in 97%, and ours accepts more faint ones.

**From the sound, by others.** @YevgeniyMovsesov [rebuilt nine rows](https://github.com/DenisSergeevitch/whales2human/pull/2184#pullrequestreview-6492716650) from the sound and the plan alone. The interval between shots agreed in all nine. Three steps of the plan were not exact enough: where a shot begins, how its rise is measured, and how the click band is read at the shots. There his results differed. We have [spelled these steps out](../../experiments/air-gun-beat/plan.md#spelled-out-later) and changed nothing in the program. From that text alone another model then found the same 47 shots and 439 clicks ([its program](../../experiments/air-gun-beat/second/from_text/from_text.py)).

## After the verdict

**Our check left out too much.** It should drop recordings in which the shots themselves are heard among the clicks. It dropped 8,865 of 12,082: 45% of those with the faintest whales, 96% of those with the loudest. Louder clicks trip it more often even without regular shots: there it fires in 60% of the 12,775 whale recordings in which it could be computed ([numbers](../../experiments/air-gun-beat/check_trips.txt)).

[Before looking at them](https://github.com/lemonleks/whales2human/commit/0a0a549b74d4175d2a7435f794f558de9d98f872) we wrote down the same comparison without that check. If shots hide clicks in these recordings, that could look like a reaction.

| What the planted reaction adds, over what the shots did | Recordings | Delay: our score, second program's | Pause: our score, second program's | Both say |
| --- | ---: | ---: | ---: | --- |
| Left out by the check | 8,865 | 3.8 and 4.4 errors | 4.1 and 4.4 errors | no to both |
| All together | 12,082 | 5.2 and 4.3 errors | 3.0 and 3.9 errors | no to both |

The second program scored the shots and clicks that ours found, without knowing our numbers. It laid its deaf whales only into recordings that had passed its own check. [Our numbers](../../experiments/air-gun-beat/posthoc.txt), [its numbers](../../experiments/air-gun-beat/second/after-left-out.txt).

## A false start

The scan first began with an earlier rule. An audit with made-up whales then showed that this rule could give a false yes and a false no. We stopped before any score existed. The 4,218 recordings that were or may have been opened by then do not count ([what was broken](../../experiments/air-gun-beat/plan.md#what-other-models-broke)). @lwroo had [found one of the holes](https://github.com/DenisSergeevitch/whales2human/pull/2184#issuecomment-7997662828) in review: a single pair of pauses could make a yes. We saw that comment only after the score. The rule used here asks for pauses on at least 40 station days, and its pause score rests on 1,374 pairs on 334 station days, at most 1.8% of them from one day ([numbers](../../experiments/air-gun-beat/pairs.txt)). As the plan promised, we also applied the earlier rule to the 3,217 recordings: it says [no to both](../../experiments/air-gun-beat/second-version.txt).

## What it means

- **For whale and whale:** the beat of hunting clicks looks like a poor place to search for answers. [T-1171](side-by-side.md) found no push of the neighbours' clicks together above about 4 ms, and here a steady delay of 20 ms after a loud shot is ruled out.
- **It does not show that air guns are harmless.** A whale that falls silent or leaves is not in these recordings.
- **We cannot prove that a whale heard a shot.** Far shots are mostly below 200 Hz, and nobody has measured how well a grown sperm whale hears there.
- **An average.** If the whales came 20 ms later at only two of the four stations, the rule would say yes in 55 and no in 18 of 100 made-up studies.
- **Shots went on for weeks.** Whales may have grown used to them.
- **Nobody saw the whales.** One whale can be in many recordings of a day.

## Next test

**Done in [T-2565](../../discoveries/air-guns.md):** in the long recordings the whales neither pause after one shot in 20 nor click 8 ms later or sooner. This was the proposal:

**Pauses, in longer recordings.** The same recorders also took 11 minutes every 20 minutes, up to 4 kHz, with about 60 shots instead of 6. We have not opened them at the four test stations. On stations 14 and 16 our program follows a sperm whale in the last minute of 39 of 60 of them. In 20 it clicks at the same pace, within 5%, as the whale in the short recording right after. By chance it would be 6 ([table](../../experiments/air-gun-beat/long_recordings.csv), [program](../../experiments/air-gun-beat/long_recordings.py)). First fix a check that a loud whale does not trip. The no fails if pauses begin in step with the shots.
