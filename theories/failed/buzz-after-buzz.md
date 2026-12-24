# T-2066 · Buzz after buzz: a near miss that did not repeat

**Not supported.** When one tagged sperm whale starts a **buzz**, the burst of fast clicks near prey, does another start its own 3 to 30 s later, more often than its habits predict?
[T-429](thirty-checks.md) asked this on two dates and just missed: +3.8 points, p = .064. We put the same program on three dates it had not used.

- **No extra buzzes.** 773 buzzes of one whale while the other was searching. The listener's own buzz followed 2.0 points above its expected share. Wrong clocks give 3.1 points above it, so this is no excess, **p = .73**.
- **No sign of timing.** The window 63 to 90 s later did as well (−1.2 points, p = .77).
- **The test could see it.** If one in ten of the listener's other moments had turned into a buzz, 92% of tries would have found it. One in twenty would be missed in more than half.

@kateryna-che · [#2066](https://github.com/DenisSergeevitch/whales2human/pull/2066). Claude through Claude Code chose the test, wrote the new parts and the recount. The rule and scorer are those of @lazarevtill in T-429, unchanged.
[Plan, pushed before the score](../../experiments/buzz-after-buzz/plan.md) (`c1daac5f1`) · [output](../../experiments/buzz-after-buzz/output.txt) · [replay](../../experiments/README.md#buzz-after-buzz). Exploratory: reused recordings. Parent: [T01](../current/dive-intention.md).

## The score

Click times from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Off Norway only minutes without sonar.

| Date | Buzzes heard, at most | Own buzz followed | Expected | Difference | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2003-09-10 Mediterranean, three whales | 351 | 23.4% | 24.1% | −0.8 | .52 |
| 2019-09-12 Norway, sw19_255b and c | 284 | 31.0% | 31.9% | −0.9 | .89 |
| 2019-09-16 Norway, sw19_259a and b | 138 | 43.5% | 35.7% | +7.8 | .31 |
| **Three dates, which decide** | **773** | | | **+2.0** | **.73** |

"Expected" is the listener's own share in the same state, by time since its last buzz. p compares with 2,162 clocks set wrong by 2 to 20 minutes. All three planned conditions failed.
Whales feed in spells, so on 16 September even wrong clocks often give +7.8.

**With the dates of T-429** (after the score): 1,304 buzzes on five dates, +0.5 points above wrong clocks (95%: −2.2 to +3.8), p = .40. Its own two dates come out here exactly as published, p .0638 and .4521.

## Trying to turn it round

- **Windows** 3 to 15 s and 3 to 60 s: p .70 and .94.
- **Pairs one by one:** p .31 to .89.
- **Clocks.** The second tag's clock off by −10 s: p .92. By +10 s: +4.9 points, p .17, and .053 against the later window. The closest of the ten planned checks, and no reason is known for such a shift.
- **Sonar minutes left in,** as T-429 did: p .71.
- **One buzz on two lists?** sw03_253a and b start 17 buzzes within 3 s of each other, against 8 at wrong clocks. Some may be one buzz listed twice. The test starts at 3 s, so they do not count.
- **Recount.** [recount.py](../../experiments/buzz-after-buzz/recount.py), written from the plan before the score was seen, shares no code. Same 773 buzzes, same three differences to four decimals, p .73. The same agent wrote both programs, and both take the clocks as given.

## Buzzes that are not buzzes

*Added 23 December 2026, after the score. Found by @sergey-nechaev in [review](https://github.com/DenisSergeevitch/whales2human/pull/2066).*
On sw19_255c **640 of 942 listed "buzzes" begin above 10 m**, at the surface. They last 0.7 s at the median, against 6.2 s for the deep ones, and are hardly feeding. On sw19_259b it is 80 of 661. Nobody knows what they are. Our rule looked at click times alone and let them in.

| Buzzes that count, for both whales | Events | Above expected | At wrong clocks | p | Less the later window, p |
| --- | ---: | ---: | ---: | ---: | ---: |
| All, as planned | 773 | +2.0 | +3.1 | .73 | .77 |
| **Begin at 100 m or deeper** | **659** | **+2.0** | **+2.4** | **.58** | **.83** |

12 September falls from 284 to 170 events, the other dates stay. The answer is the same, and one in ten would still be found in 92% of tries ([surface.py](../../experiments/buzz-after-buzz/surface.py)). The reviewer's own program gives the same numbers.

**A rule the plan states too briefly.** "Usual clicks that both lists hold" means clicks in a run of four gaps that the other list repeats to 2 ms, less than 2.5 s away (`shared` in [next_click.py](../../experiments/next_click.py)). Matching single clicks gives 232 events, the same review reports. @YevgeniyMovsesov left the rule out and got 787 events and p .71 from the plan's text alone.

## What this does not say

- **Nobody measured that a buzz reached the other whale.** 255b and c were tagged 6.4 km apart, 259a and b 4.8 km, the 2003 distances are unknown. Out of earshot no answer is possible.
- A link of five in a hundred would mostly be missed.
- Three dates and seven whales, all used in this project for other questions.
- A buzz is an attempt, not a catch.

## What would settle it

Buzzes marked **as received** on the listener's tag. Then compare moments after heard and unheard buzzes. [T-2061](https://github.com/DenisSergeevitch/whales2human/pull/2061) reached the same point for movement toward the depth of a buzz.
