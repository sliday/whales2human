# T-2421 · Companions off Dominica again shared news about their course on three other dates. That they turn together was seen in one of the three pairs, over half an hour

**Repeated, as planned.** What a whale's own past does not foretell about its next ten minutes of course agreed between companions at +.19 (chance +.02, p = .007). The six pairs that suggested it gave +.21. A second program gives +.19, p = .002.
**But the score is wider than its name.** It also counts a common course that drifts. If only turns are counted, from the last ten minutes to the next ten, nothing is left on the new dates (+.01, p = .55). Over 30 minutes there is something (+.45, p = .004), **but only one new pair carries it**, 100a/b (+.63, larger than at any of the 78 other alignments of its two records, p = .013). The other two are not beyond chance (p = .41 and .27). Their compasses are repaired, and with the other possible repair both turn the other way and the sum is −.02 (p = .14).
**So we say less than before:** that companions follow one course as it changes over some half hour has independent support from one new pair. That they turn within the same ten minutes is seen on the old dates (+.19, p = .0002) and not on these.

*Corrected on 24 December 2026 after the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/2421), which found that the half-hour number hangs on the repair. The planned verdict stays.*

@Danikanik · [#2421](https://github.com/DenisSergeevitch/whales2human/pull/2421). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · 24 December 2026 · [plan, public before the score](../../experiments/course-again/plan.md) · [output](../../experiments/course-again/output.txt) · [replay](../../experiments/README.md#course-again)

## The test

The measure of [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) with frozen weights, on three pairs it had left out: 106a/b on 16 April 2014, 114a/b on 24 April 2014, 100a/b on 10 April 2015. Their clocks have since been checked with cameras, within 2 seconds for 106a/b, 5 for 100a/b, and 2 for 114a/b from one dive of each tag ([#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) by @AndreyBobrov). Body direction from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al. 2024, CC BY 4.0), cut where a tag came off ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). **The clock, the end and the bridged seconds of every record are in the [table of T-2420](silence-course.md#after-the-review).** They decide the 175 moments, and this test uses them unchanged. Chance: the second whale is moved round its own record by half an hour or more.

| | Agreement | By chance, 95% up to | p | Moments |
| --- | ---: | ---: | ---: | ---: |
| Six old pairs, same program | +.205 | +.091 | .0001 | 404 |
| **Three new pairs, 10 min (decides)** | **+.191** | +.135 | **.0067** | 175 |
| 106a/b | +.53 | +.22 | .011 | 52 |
| 114a/b | +.03 | +.21 | .45 | 70 |
| 100a/b | +.25 | +.20 | .042 | 53 |
| 5, 20, 30 min | +.16, +.52, +.70 | | .009, .0005, .0005 | |
| The magnetometer blamed for 106b and 114b | +.10 | +.10 | .053 | 175 |

*Corrected on 24 December:* p of a single pair was .0005, .43 and .03. Our program drew alignments with repeats, and a pair has only 59 to 94 of them. Now each counts once ([pairs_exact.py](../../experiments/course-again/pairs_exact.py)). The sum of three pairs is not affected, since three independent shifts have some 500,000 combinations.

With a fifth of the news in common the test says yes in 92% of made-up seas, with none in 2%.

## Trying to break it

All of this was chosen after the score, except the second program.

- **A common turn or a common course?** The weights of the test add up to .80. A whale that holds its course leaves a fifth of it as news. Two whales on one course that drifts through the day then agree without turning at the same time. [turns.py](../../experiments/course-again/turns.py) counts signed turns only:

  | Turn between the last and the next | New pairs | p | Old pairs | p |
  | --- | ---: | ---: | ---: | ---: |
  | 5 and 5 min | +.01 | .51 | +.06 | .12 |
  | **10 and 10 min** | **+.01** | **.55** | +.19 | .0002 |
  | 20 and 20 min | +.30 | .045 | +.17 | .001 |
  | 30 and 30 min | +.45 | .004 | +.17 | .0002 |

  **The same with the magnetometer blamed for 106b and 114b, and by pair** ([turns_check.py](../../experiments/course-again/turns_check.py)). 100a/b needs no repair. In this table 114a and 100a end where they came off, which changes little. **For a single pair p counts each alignment of the two records once.** There are only 43 to 98, so p cannot fall below .01. Our first version drew them thousands of times with repeats and gave .0002:

  | New pairs | 10 min | 20 min | 30 min |
  | --- | ---: | ---: | ---: |
  | All, repairs as above | +.03 (p .48) | +.29 (p .07) | +.45 (p .006) |
  | **All, magnetometer blamed** | −.03 (p .51) | +.16 (p .09) | **−.02 (p .14)** |
  | 106a/b, as above / magnetometer | +.34 / −.34 | +.37 / −.37 | +.30 (p .41) / −.30 (p .61) |
  | 114a/b, as above / magnetometer | −.05 / +.05 | +.05 / −.05 | +.37 (p .27) / −.37 (p .75) |
  | **100a/b, no repair** | .00 (p .46) | +.57 (p .011) | **+.63 (p .013)** |

  The new dates are too few to exclude a turn in common over ten minutes: chance alone reaches +.17.
- **Without one date** p is .07 (106 out), .0002 (114 out) and .09 (100 out).
- **Second program,** no code shared, whales of other dates as chance, weights fitted on the old whales: +.191, p = .002.
- **Clocks** wrong by up to two minutes change nothing (+.18 to +.20).
- **Two more tags had come off earlier than we knew** (114a at 27,988 s, 100a at 20,510 s; T-1632, taken over by #1953 after our score). Cut there, the result is +.186 (chance up to +.132), p = .008, on 173 moments, +.09 and p = .058 with the magnetometer blamed. The second program gives +.188, p = .002. The forecast keeps its 6.8%.
- **Depth:** both below 100 m +.13 (p = .21, 70 moments), one of them shallower +.22 (p = .006).
- **Large turns are rare.** Both whales turned by over 45 degrees in 4 of 88 stretches of ten minutes, to the same side in one.

**The hourly result stands this test.** The same doubt could touch [T-1929](https://github.com/DenisSergeevitch/whales2human/pull/1929) in the Gulf of California, whose weights add up to .69. There the plain change of velocity from one hour to the next agrees at +.68 (p = .0001, 187 pair-hours), as the planned score did (+.70), and at −.06 for whales over 20 km apart.

## What this means for the question of the project

- **One of the few things about pairs here that held on dates it was not found on.** It is about swimming together. It says nothing about who leads or whether they listen.
- **Does the companion's course now help to forecast a whale's next ten minutes?** Perhaps. This is another question than agreement at one time, and [forecast.py](../../experiments/course-again/forecast.py) asked it after the score, without a public plan. Weights were fixed on the old pairs. On the three new dates the companion takes 6.8% off the error left by the whale's own last 10, 30 and 90 minutes (+9.8, +6.8 and +3.8%). Its course at another time of the day adds 10% of error, p = .0001. But over all seven dates, each forecast from the other six, it is **+3.8% (−3.6 to +11.1)**, with −13.5% on 19 March 2015. With the magnetometer blamed the new dates give −0.6%. So it is a lead, and not yet a forecast that a test of sounds would have to beat.

## Limits

- Three pairs, one of which shows nothing. All off Dominica. The dates are new to this question only.
- Two of six compasses are repaired, and the repair was chosen because these companions then swim alike ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)). For 106 and 114 the score is therefore partly circular. Only 100a/b is free of it: +.25, p = .042. With the other repair p is .053.
- **The half-hour reading rests on 100a/b alone** among the new pairs. For 106 and 114 the choice of repair decides the sign of their turns.
- Shared prey, one current or the shape of the coast would give the same.
- One agent wrote the plan and both programs.

## What would settle it

Pairs with whole compasses on new dates, scored on signed turns, with about twice as many hours as here.
