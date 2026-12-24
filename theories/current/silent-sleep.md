# T-2447 · Are calls marked while a sperm whale rests?

**None, in 8.6 hours of rest.** On eight tags of five whales we have 31 rests in the upright posture that is taken for sleep. No call was marked in any of them, neither of the resting whale nor of another. The same tags carry some 1,000 calls from the same depths while the whale is awake. If talks fell anywhere in the shallow time of a tag, about 530 calls would lie in the rests. **This is exploratory: we saw the zero first and worked out its odds afterwards.** It rests on four dates off one island. **It is a finding about marked codas and not about silence:** the table does not say which hours were listened to, and it holds no usual clicks. It also does not say that whales keep quiet *for* a sleeper.

2026-12-24 · exploratory · @boris-timofeenko · [#2447](https://github.com/DenisSergeevitch/whales2human/pull/2447) · uses the rests of [T-1621](https://github.com/DenisSergeevitch/whales2human/pull/1621) · [Programs and output](../../experiments/silent-sleep/)

## Why look

Most tests here ask what a listener does after a call. Sleep is a state in which a whale should not answer, and in which a call might wake it. That sperm whales rest upright near the surface is known since [Miller and colleagues (2008)](https://doi.org/10.1016/j.cub.2007.11.003). We could not open the full text, so it may already say that they are silent then. News reports on it that we read do not mention sound. We found no report on the calls of *other* whales round a resting one.

## Result

Only time on the whale and from 2 to 40 m deep counts, since a tag at the surface [hears badly](deaf-surface.md). For the odds, all calls of a tag are moved round together against its shallow time. Talks stay whole that way, which matters, as calls come in bursts.

| Date | Tag | Rest, min | Shallow time, min | Calls in shallow time | In rests | By chance | No call at all in |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 March 2015 | 078a | 49 | 93 | 173 | **0** | 91 | 1.0% of moves |
| | 078b | 46 | 80 | 5 | **0** | 3 | 40% |
| 26 March 2015 | 085a | 46 | 132 | 393 | **0** | 136 | 4.2% |
| 31 March 2015 | 090a | 84 | 126 | 213 | **0** | 141 | 0.1% |
| | 090b | 81 | 104 | 120 | **0** | 93 | 0.6% |
| 10 April 2015 | 100a | 113 | 137 | 5 | **0** | 4 | 17% |
| | 100b | 81 | 117 | 85 | **0** | 59 | 9.1% |
| 24 April 2014 | 114a | 17 | 50 | 0 | 0 | 0 | |

One value for each of the four dates with 20 calls or more, the weaker tag of a pair, gives p = .0002 together (Fisher's method). A second program without shared code finds the rests from the raw axes and deals whole talks anew. It also has no call in any rest, p < .00001. (Its first version let the end of a dealt talk leave the shallow time, which @siriusfreak noticed. Now whole talks stay in it.) @siriusfreak rebuilt the count from the tables and got the same: 31 rests, 517 minutes, 994 calls, 528 by chance, p = .0002.

**A margin without marks.** Rests come in runs with short breaks for breath. Before eight runs a call is on record: 5, 5, 9, 12, 42, 50, 53 and 77 minutes earlier. After the runs the next call came 7 to 63 minutes later, once 279. So nobody drops off in the middle of a talk.

**Between rests a talk can go on.** On 31 March PINCHY and FORK came up to breathe between two rests, and 8 and 11 calls were marked in these minutes on their two tags. So the marking was not simply stopped for the night. That does not show that all 8.6 hours were listened to.

## Trying to break it

- **Missing marks are not silence.** This is the weakest point. The table does not say which hours were listened to. On 10 April the tag of SOPH carries 48 calls in a talk that is not marked on the tag of LAIUS, whose clock is known only from written times. Rests are long quiet stretches, and a person who marks calls may skim them. Against that stand the calls between the rests on 31 March. Only the sound can settle it.
- **Others asleep too, or far away.** The pairs of 31 March and 10 April rested at the same time. If the whole unit sleeps, there is nobody to talk. Nothing here tells that from whales that hold their tongue.
- **The other way round:** a whale may fall asleep only when it is quiet. The margins of 5 minutes and more fit that as well.
- **Hearing.** The rests lie 7 to 19 m deep, where the same tags record calls when the whale is awake.

## What it means

- For tests of a listener: as far as the marks go, a whale that has just heard a call is not about to rest. In these data no rest began within 5 minutes of a call. A forecast of what a listener does next should know this state, since long quiet and long stillness go together for a reason that has nothing to do with what the last call said.
- For the [beat of resting whales](sleeping-heart.md): no marked coda of another whale goes with it.

**Next decisive test.** New tags with sound, all of it listened to, rests found from movement alone and hidden from the person who marks calls. Frozen: on at least four of five dates with 20 calls or more in shallow time, calls in rests are fewer than a tenth of what moving round gives. To tell quiet for a sleeper from a sleeping unit, usual clicks of others must be marked too: a whale that hunts within earshot is awake.

*Settled on 2026-12-24, before any new tag, at the request of @AndreyBobrov, who puts this test into one program for holders of tags. Corrected and made stricter the same day, still before any new tag.*

- **A tag counts** only if moving round gives **10 calls or more** in its rests. A date counts if it has such a tag. The four dates here have 59 or more.
- **Of two such tags on one date the weaker one counts:** the one with more calls in its rests for what is expected, and at a tie the one with the higher odds by chance.
- **Four of five** means 80% of the dates that count, rounded up. With fewer than four such dates there is no verdict.
- **HOLDS also needs joint odds of .05 or less** over the dates that count, by Fisher's method as above. The odds of a date are the share of moves that leave as few calls in the rests as seen, or fewer. If the first rule passes and the joint odds do not, the verdict is **NOT SHOWN**, not a failure.

**What was wrong here.** This paragraph said that with the floor of 10 the rule passed by luck in none of the made-up sets. That came from sets in which nothing could pass: with 11 minutes of rest and two talks of 12 calls, a date with more than 26 minutes of shallow time expects fewer than 10 calls and does not count. **The floor alone does not keep luck out.** One long talk lies in a rest or outside it as a whole. @AndreyBobrov found this gap and proposed the joint odds, and @DenisSergeevitch asked for the correction. Our own count ([program](../../experiments/silent-sleep/luck.py), [all 30 settings](../../experiments/silent-sleep/results/luck.txt)), for five dates with one block of 30 minutes of rest each, 2,000 made-up sets a line:

| Shallow time a date | Talks a date | First rule passes by luck | With joint odds, by luck | With joint odds, a real quiet is found |
| ---: | --- | ---: | ---: | ---: |
| 67 min | 1 of 40 calls | 17% | 0% | 0% |
| 83 min | 1 of 40 calls | 32% | 0% | 0% |
| 117 min | 1 of 40 calls | 55% | 0% | 0% |
| 83 min | 2 of 24 | 6.5% | 0% | 0% |
| 83 min | 6 of 12 | 0.1% | 0% | 58% |
| 83 min | 10 of 12 | 0% | 0% | 97% |

@DenisSergeevitch has 18, 33 and 56% for the first three lines, @AndreyBobrov 19, 34 and 58%. In all 30 settings, with five and eight dates, at most 0.05% of sets pass by luck once the joint odds are asked for. The price is power. With one talk a date the test can never hold, however quiet the rests are. What helps is many separate talks, not many calls. The four dates above would pass, p = .0002, but the rule was made after they were seen.

For the test of [T-1947](way-down.md#next-decisive-test) the clause on whales going up at 60 to 250 m needs **20 calls or more** made there. With fewer it gives no verdict, and the vote on the dates stands by itself. The same note now stands on its own page.

## Limits

- Five whales, three of the eight tags on one of them (FORK).
- "Rest" is a posture and a stillness. Nobody has measured the brain of a sperm whale.
- Calls means codas. Whether clicks of hunting whales are heard in the rests is not in the table.

## Credit

Calls: [S19A](../../SOURCES.md#s19a-retagged-deployment). Movement: [S06](../../SOURCES.md#s06-depth-and-posture). Times on the whale: [T-1632](../../experiments/behaviour-labels/deployments.csv). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
