# T-1936 · If a reaction depends on the situation, how much harder is it to see?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · [#1936](https://github.com/DenisSergeevitch/whales2human/pull/1936) · 23 December 2026 · control on another species, no whale result · [Plan, not public before the score](../../experiments/bat-control/plan.md) · [Replay](../../experiments/bat-control/README.md)

**A hundred calls show nothing, even when the reaction is real.** We planted reactions of a known size among 19,274 calls of captive fruit bats, where the addressee is seen. With 100 calls they were found in 4% of tries, no more than by chance. With 3,000 calls a reaction that is alike everywhere was found in 77%. **If half of the situations turn it the other way, a model of the average finds it in 13% with 3,000 calls and 55% with 9,000.** That it *depends on the situation* is seen in 41% and 93%.

**Take the warning, not the numbers.** They hold for this planted effect and this rare outcome. They do not say that whales need 9,000 calls.

**The bats' own calls showed no such reaction to rhythm.** Whether the addressee then left could not be told from the rhythm of the call, on average or by situation, beyond what was known before the call. A reaction as strong as the planted one is unlikely here. A weaker one is not excluded.

## Why bats

Most listener tests here fail, and [T-1467](fair-chance.md) found that at most about a third of the tests it judged could have seen a plausible effect. [T-1419](human-control.md) tried two of our tests on people. One question was left: a call may make one animal leave and another stay, depending on what is going on. People and apes do not all do the same thing after an alarm. An average would hide it.

To study that one needs calls with a known caller, a known addressee, a known situation and both animals in view. [Prat, Taub, Pratt and Yovel](https://doi.org/10.1038/sdata.2017.143) published such a record for Egyptian fruit bats. We used only what coda tables have as well: the times of the sounds.

**What was known.** From the same colony, [Prat, Taub and Yovel 2016](https://doi.org/10.1038/srep39419) told the outcome of a quarrel, parting or staying together, with 62% balanced accuracy against 50% by chance. They used the spectrum, and state that they "did not include any temporal information". They did not ask how many calls that takes or whether the link of call and response changes with the context, and mention no control for what the animals did before.

## What was done

- **Cases.** 19,274 calls on 250 days, nine situations, caller and addressee known, the addressee's action seen before and after. It flew or crawled away in 1,447 of them, 8%.
- **Eight signs of rhythm**, such as number of sounds, rate, and length of sounds and pauses.
- **Three models** of whether the addressee leaves. A: what was known before the call, that is the situation, who calls whom, and what both did before. B: A and the rhythm. C: B, with the rhythm free to act differently in each situation.
- **Half of the days** were set aside by a seeded draw and opened once. Whole days are the units.

## Result

| On 9,991 calls of 125 held-out days | Loss saved | p | Recount, p |
| --- | ---: | ---: | ---: |
| Average effect of rhythm, A to B | −0.23% | .79 | .80 |
| Rhythm by situation, B to C | +0.02% | .46 | .90 |
| Both, A to C | −0.21% | .71 | .92 |

We had predicted that the second line would show something. It does not. With only the first two sounds of a call it is the same.

**A second agent recounted everything** from [a page of method in words](../../experiments/bat-control/recount/METHOD.md), without our program or results. It gets the same cases, 60.6% below and a like table of planted reactions ([output](../../experiments/bat-control/recount/output.txt)). Its folds chose another penalty for model C, hence the other p in the second line. The reading is the same. It found the test cautious: useless signs make a forecast worse, so a p of .8 to .9 is what "nothing there" looks like.

**Rhythm does tell the situation, weakly.** Of two calls of one day in different situations it ranks 60.6% right (chance 50%). Isolation calls of pups stand out, with 82 to 92%. By the same rule exchanges of codas told going down, coming up and staying shallow in 90% ([#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895)). The tasks differ, so this is no ranking of species.

## How many calls it takes

The real cases stay, and the departures are drawn anew: as likely as the situation makes them, plus a reaction to the rate of the call. One standard deviation of rate multiplies or divides the odds of leaving by 1.65.

| Calls to train and as many to test | Alike everywhere: average model | Opposite in half of the situations: average model | Opposite: model with situations | Opposite: situations over the average model |
| ---: | ---: | ---: | ---: | ---: |
| Compared with | known before the call | known before the call | known before the call | **average model** |
| 100 | 4% | 4% | 4% | 4% |
| 1,000 | 28% | 4% | 9% | 15% |
| 3,000 | 77% | 13% | 38% | 41% |
| 9,000 | 100% | 55% | 98% | **93%** |

The last column asks the same as the second line of the result above: does the reaction depend on the situation? 500 tries each, 200 with 9,000 calls, error 1 to 7 points. With no reaction planted 0 to 3% are found. A weaker reaction, odds times 1.35 and opposite in half of the situations, is seen to depend on them in 18% even with 9,000 calls.

*Changed on 23 December after [a full recount by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1936#issuecomment-7982408766), who got every number of the first version exactly: the last column was missing, and with 100 tries chance alone had put 8% above 2%.* In the recount one of 1.28 that is alike everywhere is found in 50%, and its opposite kind in 3%. What counts is the number of departures: 9,000 calls hold about 630.

**So here a situation-bound reaction costs about three times as many calls as a common one.**

## What it means for the whales

- **"Not shown" on a hundred codas says very little.** It would say little about animals that do answer each other.
- **Averages can hide opposite reactions.** If the situation is known, let the cue act by situation. But expect to need more cases, not fewer.
- **Do not copy the numbers.** Leaving is rare here, and two males supply most of it. Whale outcomes such as depth or time carry more per case, and other tests may need fewer.

## A trap we fell into

Our first program had not converged for weak penalties and settled on too strong a one. Then the effect by situation passed, p = .042. The base model was held back so much that rhythm stood in for who was dealing with whom. With the penalty that the open days choose it is gone. At no penalty did rhythm beat what was known before the call. **An interaction found beside a base that is penalised too hard is worth a second look.**

## Limits

- **Nobody can check the order of our work.** The first public commit holds the plan and the results together. The sizes of 9,000, the weaker reactions, the controls without a reaction and the number of tries were added after the plan and after the score.
- **The planted reaction flatters the model with situations.** It is told the right situation for every call, and the reaction has just the shape the model can fit. The rate of a call was put on one scale over all days, held-out ones too. That touches the planted tries, not the real score.
- **Some situations hold almost no departures.** On the open days there is none in grooming and in mating protest.
- **Two males make 70% of the departures**, 1,006 of 1,447. Without them nothing appears either.
- **A small effect is not excluded, and there is a hint of one.** Over other random splits of the days rhythm gains a little on average, and over all 250 days together it beats 59 of 59 shuffles. It is tiny, was seen afterwards, and points the way a call cut short by the departure would.
- **Days are not strangers to each other.** 84 of the 125 held-out days touch an open one. Without the shared nights the result is the same. Splitting by calendar instead gives a striking false hit (p .0001), because departures become rarer over the year.
- Captive bats at close range, with one coarse outcome. A bat that stays may still have answered.
- Rhythm is not the whole call. For these bats the spectrum carries more, by the authors' result.
- The action after is noted at the end of the whole interaction. A long call may be long because nobody left. The check with the first two sounds is meant for that.
- The same bats are in both halves. The authors put the labels at about 98% right for the animals and 96% for the situation.

## Next step

For the project: before a listener test on whales, plant a reaction that turns with the situation and state how many cases it needs. For the bats: the same test with the spectrum, which needs the sound.

**Added 24 December 2026.** [T-2675](bat-listener-names.md) reads the sound of the same archive and asks another question: whether a call tells whom it is meant for. It does a little, but a name is not shown.

## Sources

The record: Prat, Taub, Pratt and Yovel 2017. The published result from the spectrum: Prat, Taub and Yovel 2016. Both in [SBAT](../../SOURCES.md#sbat-egyptian-fruit-bat-calls).
