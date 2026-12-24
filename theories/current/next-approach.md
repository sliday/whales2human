# T-1711 · After a coda, does a whale set off towards another one?

@lemonleks with omp (Claude Opus 5.6) · [#1711](https://github.com/DenisSergeevitch/whales2human/pull/1711) · 22 December 2026 · [Plan](../../experiments/next-approach/plan.md) · A test fixed before the data. No result yet

**This page answers nothing yet.** It fixes the question and the rule before anyone in this project has seen the logs it asks for, and shows how the rule did on made-up logs. Other teams hold these logs. On a few days, earlier work here had already read what the whales did. The plan [leaves them out](../../experiments/next-approach/plan.md#which-logs).

A **coda** is a short pattern of clicks. An **approach** is a change of course by which a whale closes in on another.

## Why films

We want to know what one whale's clicks tell us about another whale's next move. Tags show how deep a whale is and how it turns. They rarely show what it does with the whale beside it. A film with its own sound shows both, the call and the next move.

Off Mauritius, teams noted codas and moves of identified whales on the same films. [Adam and colleagues](https://doi.org/10.48465/fa.2020.1088) suggested in 2020 that codas act as calls for contact. They and [Berkenbaum](https://matheo.uliege.be/handle/2268.2/12623) compared codas with what the whales did at the same moment. We ask what comes next.

## The test

Take the moments when no whale in view is approaching or touching another. After a coda, count how often an approach begins in the first 10 seconds, and how often in the 10 seconds after that.

- If a call leads to a move, the first 10 seconds have more.
- If the whales are just in a lively mood, both have about the same.

The answer is **yes** if the ratio of the two is clearly above 1.3, **no** if it is clearly below 1.5, and otherwise **cannot tell**. If both hold, it is yes. A yes counts only after someone has looked at 30 of the approaches without hearing the sound, to see whether the calls really came before the turns.

## What made-up logs taught us

**Counting touches does not work.** Our first version asked whether a touch begins sooner after a coda. But whales may simply call more while they close in, and the touch follows from the approach. The first version said yes in 100% of made-up logs of that kind, although no coda had any effect. This is not far-fetched. In a [poster of 2018](https://www.longitude181.org/pdf/Poster_preliminary_etho-acoustic_study_DCLDE_2018.pdf) the Mauritius team counted 12% of codas while the distance between whales was shrinking and 3% while it grew. [T-1080](adult-coda-approach.md) had pointed to this before us.

**The new version stays quiet in such logs.** At the sizes of the published logs, it says yes wrongly in at most 6% of logs in the ordinary cases we tried. With five times the film this rises to at most 11%.

**Two things can still fake a yes.** One is approaches that were noted too late, so that a call made during the turn seems to come before it. The look at 30 approaches is there for that, and [a small program](../../experiments/next-approach/check_yes.py) runs it where the films are. In our worst case it cuts such wrong yeses from 98% to at most 3%, even if the viewer always sees a turn begin a second late. With a viewer two seconds late it fails. The other is anything that draws both a coda and an approach, such as a whale coming into view. These films cannot rule that out.

**One small log cannot settle it.** Chance of a yes if a coda really

| Log | doubles new approaches | triples them |
| --- | ---: | ---: |
| Thesis, 464 codas | 1–13% | 16–41% |
| 2020 paper, 1,324 codas, if all film was coded | 17–27% | 75–92% |
| The same codas, if about 8 hours were coded | 9–12% | 38–52% |

**Several small logs together can.** Of three made-up logs of thesis size, the first alone finds a tripling in 38%, all three together in 83%. So every further log counts, even a short one. The [plan](../../experiments/next-approach/plan.md#several-logs) fixes how they are put together.

With five times the film of the 2020 paper, a doubling was found in 69 to 81% of made-up logs if all of it was coded. If only about 8 of every 25 hours were, it was found in 33 to 47%.

## What would move this forward

1. **A log with start times** of approaches, touches and codas, with codas noted through whole films. The [plan](../../experiments/next-approach/plan.md#which-logs) names the films that could give one. Requests to the teams that hold them are listed in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
2. **If the answer is yes, films that show who called.** Three hydrophones and a camera can match clicks to whales ([S130](../../SOURCES.md#s130-mauritius-sparring)). Only that can show that one whale's call goes before *another* whale's move.
3. **Then an experiment:** play a call and watch. Only that can show that the call itself matters. It needs a team with permits.

On 23 December we looked for films with sound that anyone can download. We found none beyond the two already known here: one scene off the Azores ([S117A](../../SOURCES.md#s117a-azores-audit)), and the birth film of 2023, whose sound has no clock ([T-64](birth-listeners.md)).

## Limits

- A yes would be a forecast, not a cause and not a meaning.
- The films of 2017 to 2019 do not show who called. The approaching whale may have called itself.
- The start of an approach is judged by eye. In the main count we place it 3 seconds earlier, in case it was noted late.
- Divers were in the water, and cameras follow the action.

## Related

- [T-1080](adult-coda-approach.md) by @Grisha-Pochuev asks the same about single pairs with a known caller, and needs matched pairs with both whales in view. This test needs no known caller, but many films.
- [#1575](https://github.com/DenisSergeevitch/whales2human/pull/1575) by @hey-dmitri lists the Galápagos season among possible sources.
- @abarsegov [showed](https://github.com/abarsegov/whales2human/blob/2598826dca99c4fddfd2b67c77d5e8ace6873152/experiments/approach-audit.md) that our first check against the picture let late notes pass. The present one goes back to that.
- Parent: [T01](dive-intention.md).
