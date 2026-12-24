# Thirty checks: what one whale's sound predicts about another's next move

**None of the thirty held.** We wrote thirty small tests of whether one tagged sperm whale's sound or movement predicts what another does next. Each was planned and coded before scoring, then scored once. Twelve could fail as planned, and all twelve failed. Thirteen abstained because too few events qualified. The other five could not have shown an effect of the planned size on these data. The smallest *p* was .028, and the correction for thirty tests needed .0017. All dates had been used before, so even a pass would have been exploratory.

**The near misses did not survive checking.** Agents that had not written the tests tried to break the three closest results and one subset we noticed afterwards. One rested on a single direction of a single pair, and partly on feeding buzzes listed for both whales. One may come from clicks hidden by later codas. Two came from how their nulls were built, which gave smaller *p* values than the data support.

**What we learned about the sources.** On one whale that carried two tags, a pause in one click list was rarely filled by regular clicks in the other (1.2%, 95% upper bound 2.0%). The two clocks of that whale drift apart steadily by 40 ms per hour. Between different whales the delay of shared clicks moves by 18 to 22 ms per hour, which mixes clock drift with changing range. Within a minute that is under 1 ms. None of it covers skips like those on 091a (11 s) and 078c (9 to 17 s), and the Norway clock is known to a second or two only. The click list named sw16_134a comes from another tag than the Dominica record of that name, and sw16_134ad is the match. Shared clicks found all eight clocks we knew between tags, and no new one.

2026-12-22 · retired · @lazarevtill with Claude Code (Claude Opus 5.5) · [T-429](https://github.com/DenisSergeevitch/whales2human/pull/429) · [plan](../../experiments/thirty-plan.md) · [the thirty plans](../../experiments/thirty/plans.md) · [replay](../../experiments/README.md#thirty-checks) · sources [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture)

## The tests

The [next-click test](next-click.md) found nothing at the scale of single clicks. A response might lie elsewhere: in feeding buzzes, at the start or end of a dive, after codas heard during foraging, or in movement. Separate agents wrote one plan each. Another agent checked them against earlier work here and replaced four. Every plan names its rival explanation and what makes it fail.

| Theme | Predictor | Outcome | Comparison |
| --- | --- | --- | --- |
| A | Partner's echolocation events, on two tags | Listener's next event | Partner's clock wrong by 2 to 20 minutes |
| B | Codas credited to another whale on one tag | Wearer's own clicking | Other moments of the same recording |
| C | Codas heard by the wearer | Its next dive decision | Other moments, or wrong clocks between tags |
| D | Partner's movement, or sound with movement | Listener's movement | Wrong clocks |
| E | Source checks and counterexamples | | |

**Order of work.** First the plans ([commit](https://github.com/lazarevtill/whales2human/commit/3487b8d0)). Then the code, self-tests and a calibration that planted effects among wrong clocks only, all pushed before any score ([commit](https://github.com/lazarevtill/whales2human/commit/79cf7d2a)). Reviewer agents found and fixed bugs before scoring. The worst would have stopped A3 from ever passing. All thirty were then scored once from that commit. Blind scoring broke down twice. While debugging, the C5 builder saw that its outcome never occurs on three tags. The E6 builder ran the timing measure at wrong clocks 10 minutes off. Both are noted in the [plan](../../experiments/thirty-plan.md#before-scoring).

**A test holds** only if its *p* survives Holm's correction over all thirty, every date can be left out with *p* still at most .05, and more than half the dates point the stated way. It **fails** if *p* exceeds .05 or its own failure check is met. It **abstains** below its minimum counts. A test that its calibration showed to be underpowered cannot fail, only abstain or remain **not shown**.

## Result

*p* is one-sided against the test's own null. Units are the events scored, summed over dates.

| Test | Does … predict … | *p* | Units | Verdict |
| --- | --- | ---: | ---: | --- |
| A1 | a partner's buzz start, the listener's own buzz start 3 to 30 s later | .064 | 531 | Failed. One direction of one pair, and as much a minute later |
| A2 | a partner's buzz start, a pause in the listener's clicking 1 to 10 s later | .93 | 467 | Failed |
| A3 | a partner's return to regular clicking, the listener's restart within 4 s | .36 | 477 | Not shown (a 5-point rise seen in 28% of tries) |
| A4 | a partner's first clicks of a dive, the end of the listener's foraging bout within 5 min | .22 | 18 | Abstained (needs 25 events on 5 dates) |
| A5 | a partner's first clicks of a dive, a silent listener's first click within 5 min | .95 | 24 | Failed |
| A6 | a partner's pause in search clicking, the listener moving toward its depth | .38 | 1,521 | Failed. Wrong clocks give the same shift |
| B1 | a heard coda during steady echolocation, fewer clicks in the next 8 s | .062 | 10 | Failed. Clicks may be hidden by later codas |
| B2 | a heard coda in the silent descent, a later start of echolocation | .59 | 34 | Not shown (power .07) |
| B3 | a heard coda, a longer delay than after the wearer's own coda | .12 | 62 | Not shown (power .02) |
| B4 | the end of a heard coda, echolocation starting 1 to 5 s later | .41 | 11 | Abstained (smallest reachable *p* .27) |
| B5 | a heard coda, slower first echolocation clicks | .21 | 3 | Abstained (needs 8 onsets on 4 dates) |
| B6 | a heard coda in the silent descent, the wearer's own coda within 6 s | .35 | 61 | Failed. 17 of 61 replied, 33.9% expected |
| C1 | heard codas in the ascent, a shorter next surface interval | 1.0 | 13 | Failed |
| C2 | a heard coda in the ascent, a faster return to the surface | .68 | 13 | Failed |
| C3 | heard codas in the descent, the depth of that dive | .38 | 21 | Not shown (smallest reachable *p* about .007) |
| C4 | a partner's coda, the listener's next change of dive phase sooner | .15 | 29 | Failed. The partner's own phase changes predict as well |
| C5 | a heard coda while lingering at 10 to 150 m, going deep | 1.0 | 28 | Uninformative, partly unblinded |
| C6 | a heard coda during an active descent, slower descent over 2 min | .028 | 24 | Failed its own check. Its *p* comes from how the null was built |
| D1 | a partner leaving the surface, the listener leaving within 100 s | | 3 | Abstained |
| D2 | a partner starting to echolocate below, the listener leaving the surface | .86 | 8 | Abstained |
| D3 | a partner falling silent at depth, the listener stopping within 2 min | .82 | 19 | Abstained |
| D4 | a partner's sudden acceleration at depth, the listener's within 30 s | .11 | 694 | Failed |
| D5 | a partner reversing its vertical direction, the listener's within 30 s | .37 | 573 | Failed |
| D6 | a partner surfacing, the listener leaving the surface within 3 min | .36 | 14 | Abstained |
| E1 | does the click file keep one clock with the sensors through each tag? | | 21 | Abstained. Blind to the known 11 s step on 091a |
| E2 | do shared clicks give new clocks between tags? | | 27 | Void. A control failed on a 6 ms window. No new clock |
| E3 | how long is the skip on 078c? | | | Abstained. No shared clicks across it |
| E4 | do shared clicks confirm the Norway clocks? | | | Abstained. No Norway pair shares enough clicks for a clock |
| E5 | on one whale with two tags, is a pause in one list a pause by the whale? | | 589 | Abstained, as it had to: only 9 dives can qualify. 1.2% filled, 5% allowed |
| E6 | on newly clocked dates, does the listener's click lean to one place in the partner's rhythm? | | | Abstained. No new dates |

Each line comes from a script in [experiments/thirty](../../experiments/thirty/) and its [score output](../../experiments/thirty/scores/). [decide.py](../../experiments/thirty/decide.py) applies the rule: no test passes Holm.

## The near misses

Related work asks similar questions on other data. [T-342](../current/sonar-restart.md) asks whether one whale's return to buzzing after sonar predicts another's, and [T-95](delayed-buzz.md) whether a partner's earlier clicks improve a forecast on new pairs. [T-554](two-depth.md) and [T-863](../current/depth-device.md) compare the depth records of 248a and 248b, the two tags of E5. On one tag, @abarsegov [found no return to regular clicking](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7932365480) after a coda heard during a lull (9.56% against 11.20% in controls), much as B1 to B5 found nothing.

**A1, buzz after buzz.** On two dates with two tags each, a listener started a feeding buzz 3 to 30 s after its partner did. It did so 3.8 points above its expected rate (*p* .064 against wrong clocks). It also did so 3.6 points above that rate 63 to 90 s later, and the planned contrast between the two windows was +0.2 points (*p* .45). The excess rests on one direction of one pair: 140b after 140a (own *p* .009). The other direction on that date goes the other way. On the 2019 date the excess a minute later is as large as in the first 30 s. Four of the listener buzzes counted are listed on both tags, which the shared-click mask missed because it was built on regular clicks only. Treated either way, these buzzes put *p* between .024 and .14. The whales fed in the same minutes. That does not show one answered the other. *23 December 2026:* on [three other dates](buzz-after-buzz.md) the same program finds nothing (773 buzzes, *p* .73).

**B1, a coda and fewer clicks.** After a heard coda during steady echolocation, the wearer made fewer clicks over 8 s than at matched moments (*p* .062, 10 codas on 7 dates). Three dates with one coda each carry most of it. The codas mostly came a few seconds after the wearer had started a bout of clicks, which is why it clicked less before them. Allowing for that leaves *p* between .03 and .18. In 7 of the 10 cases more codas followed within 8 s, and the matched moments had none. Cutting out those codas removes about half the deficit. So the click list may simply miss clicks under the codas. Dropping one matched moment, a 12 s pause, gives *p* .004. The test rules out a reduction as large as the one planted in its calibration, not a smaller one.

**C6, a coda and a slower descent.** After a heard coda while descending, the wearer gained less depth over 2 minutes than on its other descents through the same depth at the same speed and pitch (*p* .028). The *p* comes from the null. A shifted draw averages a median of 6 dates, the real score 11. Two dates never appear in the null at all, and 7 of the 24 descents lie on dives no shift can reach. Compared with its own null, each date sits at or below the middle on 9 of 11, and the date-weighted *p* is .39. By the rule set before scoring, 2 of 11 dates point the stated way, not the 10 the script printed. The plan's own check had also found the slowing already under way before the coda.

**C4 at the bottom, found after the score.** C4 also printed each dive phase separately, without a vote. When the listener was at the bottom of its dive, it ended that phase sooner after a partner's coda than in its other bottom phases (4 cases on 3 dates, *p* .0008). The partner's own phase changes did not do this (*p* .36), nor did the middle of the partner's descents (*p* .46). In three of the four the caller was descending, and one 19 March coda counts for two listeners. But a wrong clock gives each date 1 to 4 bottom cases, the real data 1 or 2, and the average of several cases varies less than one. Drawing as many null cases per date as the real data has gives *p* .083. Each real case falls at the 24th to 95th percentile of single null cases. [c4_bottom.py](../../experiments/thirty/c4_bottom.py) is this check, written after the score.

## The sources

**E5, pauses on one whale.** sw19_248a and sw19_248b were two tags on one whale. A pause of 5 to 60 s in one click list contained regular clicking in the other in 7 of 589 cases, 1.2%. The 95% upper bound, resampling dives, is 2.0%, under the 5% the plan allowed. Away from feeding buzzes none of 173 was filled, and all seven filled ones are on 248a. The test abstains by its rule of ten dives. This pair could never reach ten, because 248b's list starts after 248a's first dive. On this whale, then, a pause in one list was nearly always a pause in the other too. Whether that holds for the whales and tags behind A2, A3, B1 and the [next-click](next-click.md) pause test is not shown. Where both tags recorded, each list holds 97 to 100% of the other's regular clicks within 10 ms. About 11% of 248a's clicks come about 7 ms after their twin on 248b, perhaps a different pulse of the same click.

**Clocks drift.** The clock between 248a and 248b moves by 39.8 ms per hour, about 11 parts per million. One straight line fits every shared run over 8.8 hours to within 1.4 ms, with no steps. Between different whales the delay of a shared click is the clock offset plus a difference in travel time. On 061b/c, 090a/b and 091a/b it moves by 18, 21 and 22 ms per hour, which could be drift, a change in range of some 30 m per hour, or both. Codas give the same rates on 090 and 091, but they travel the same kind of path, so they do not separate the two. Four pairs share clicks at one time of day only, so how their delay moves is unknown. Within a minute these changes are under 1 ms, which does not touch the minute-scale timing in the [next-click test](next-click.md) or the shared-click masks. Over hours a fixed offset can be off by tenths of a second, and across a skip like those on 091a and 078c by 9 to 17 s. On the Norway pair 241a/b the offsets of shared clicks wander over 3.6 s while the two whales were hundreds of metres apart in depth. Its clock is known to a second or two only.

**E2, no new clocks.** Shared clicks found the clock of all eight pairs whose clock we knew, each within 0.1 s. Among 27 other pairs of tags on one date, none had a clock. Short stretches, 2 to 20 s per pair in all, matched on 19 of them, with listed depths that differ between the two lists, as when a nearby whale's clicks are credited to the wearer. The test is void because its one-whale control, 248a/b, reached 48% of matched minutes where the rule needed more than half. Its 6 ms window misses the clicks that come 7 ms apart. With 10 ms the control passes, and there is still no new clock.

**E1 and the list of 134a.** Fitting the clock between clicks and sensors in blocks along each tag did not find the known 11 s step on 091a. So E1 abstains, and it neither confirms nor questions any tag's clock. Its side check, completed by a checker, shows that the list named sw16_134a is another deployment: no lag within 6 hours aligns its depths with the Dominica sensor record of 134a, and its dives are shorter and shallower. The list named sw16_134ad matches that record second by second (*r* .997, median depth difference 8 m). No scored test joined the wrong list.

**E3, E4 and E6** found nothing to work with: no shared clicks across the 078c skip (@abarsegov [found none either](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7931083976), allowing for missed clicks), too few between Norway tags for a clock, and no new paired dates for E6.

## After the score

These came from the checks above, run on the frozen code. None changes a verdict.

- **Direction counts.** Most scripts counted a date as pointing the stated way by the sign of its value. The rule set before scoring counts it only if the date's own *p* is at most .5, because several nulls are not centred where the sign assumes. By that rule A6 points the stated way on 4 of 8 dates, B3 on 1 of 9, C1 on 0 of 5, C2 on 2 of 6 and C6 on 2 of 11. The scripts printed 8, 5, 1, 0 and 10. The table above leaves this count out. Only a test that passes the first two rules would need it, and none did.
- **Nulls that move dates.** Where a wrong clock or shift changes which dates or dives have events, the null can average other dates than the score. This made C6 look stronger and C1's lower tail look extreme. In C1, 41% of the shifted codas that produce a null event come from the surface interval that is the outcome.
- **Buzzes listed twice.** The shared-click mask of the A tests used regular clicks only. Buzz clicks listed on both tags pass through it.
- **A2 the other way.** On the 2019 date listeners paused slightly *less* 1 to 10 s after a partner's buzz (lower-tail *p* .04 on that date, .07 pooled). That is the opposite direction, found after the score.
- **B3's sign** comes from the wearer's own codas, after which clicking started sooner in four cases. After heard codas the delay averaged zero.

## What this does not show

- **No effect.** Five tests were too weak to see a planned effect, and thirteen had too few events. A small or rare response could pass unseen. B1, for one, cannot rule out a reduction smaller than the planted one.
- **Hearing.** We do not know how far apart the whales were. That a recorder lists a coda does not show that the wearer heard it.
- **Independence.** All dates had been used before, by us and others. The near misses were looked for in data already known. New paired dates would be needed to confirm anything.

## Replay

Commands and expected lines are in [experiments/README.md](../../experiments/README.md#thirty-checks). Each test runs on its own. The checkers' scripts are not in the tree. Their numbers can be checked with the frozen code and the steps described here.
