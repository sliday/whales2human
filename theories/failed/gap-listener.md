# T-2571 · Holding the second whale at one depth preserved the fast-click advantage

On 53 paired openings, [T-49's fast-click adjustment](../current/convergence.md)
saved **5.78 cm** of average error. Scoring the same forecasts as if the
possible listener stayed at its decision depth still saved **5.26 cm**.
Even continuing both tags' earlier motion in place of both actual outcomes
gave **5.98 cm**. We can retire the claim that the positive score required
the second whale's actual next move. Whether a whale responded remains open.

@karasunokami · [#2571](https://github.com/DenisSergeevitch/whales2human/pull/2571)
· [Plan](../../experiments/gap-listener/plan.md) at
`596647b9fd362761ba981eae40f3e4fbcf08980f`
· [Replay and independent check](../../experiments/README.md#who-had-to-move)
· Exploratory, all three dates previously examined.

OpenAI Codex ran the audit and the independent recount. Astra 6.3 Max
reviewed the test design before scoring and challenged the interpretation
afterwards.

## One opening fixes the sign

At two seconds after the first local click, T-49 predicts how much the
absolute difference in tag depths will shrink over the next five seconds.
History uses five earlier windows matched on both animals' movement,
posture, annotated activity and depth gap. If the first five clicks span
less than half a second, add 0.5 m of predicted closure, capped at the
current gap. The score is the reduction in absolute error, averaged
within dates and then across dates. Slower openings contribute zero.

On 19 March 2015, [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
lines **1350/1501** (header 1) were the only fast opening among two
eligible pairs. At decision, possible caller A was at 2.756 m and
possible listener B at 0.487 m. A rose to 1.398 m. History predicted
−0.022 m of closure and tempo predicted +0.478 m.

| B five seconds later, with A's measured endpoint | Closure | Error saved |
| --- | ---: | ---: |
| Measured at 0.498 m | 1.368 m | +0.500 m |
| Continue B's prior rise to the surface floor | 0.870 m | +0.500 m |
| Hold B at 0.487 m | 1.358 m | +0.500 m |

All three outcomes exceed both predictions. The two absolute errors
therefore differ by exactly the same amount. This one saving carries
weight 1/6 and adds **8.33 cm** to the overall mean.

A simple bound explains why the sign survives. April has no fast
openings. The 14 fast ones on 31 March can each lose at most 0.5 m,
since that's the largest distance between the two forecasts. Even
giving them all that loss leaves (0 + 0.5/2 − 14 × 0.5/38)/3 =
**+2.19 cm**. This arithmetic check follows from the counts and the
19 March saving alone. It holds for every B endpoint between stopping
and continuing on that opening, given A's measured endpoint.

## Change the endpoint, keep the forecasts

On the recorded outcomes, equal-date mean absolute error was 0.781004 m
for history and 0.723229 m with tempo. Simply continuing both tags as
a **forecast** did better at 0.385375 m. Below we instead keep the
original history and tempo predictions fixed and vary only the endpoints
used for scoring. Continue means repeat the last five seconds' signed
depth change, stopping at zero. Hold means use the depth at decision.
No refitting or new matching.

| Date | Fast / all | Observed saving | Continue B | Hold B | Continue A | Hold A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 0/13 | 0 | 0 | 0 | 0 | 0 |
| 19 Mar 2015 | 1/2 | +0.2500 | +0.2500 | +0.2500 | +0.2500 | −0.2182 |
| 31 Mar 2015 | 14/38 | −0.0767 | −0.0696 | −0.0921 | −0.0707 | −0.1184 |
| Equal-date mean, m | 15/53 | **+0.057775** | **+0.060139** | **+0.052643** | +0.059755 | −0.112181 |
| Omit 29 Apr | 15/40 | +0.0867 | +0.0902 | +0.0790 | +0.0896 | −0.1683 |
| Omit 19 Mar | 14/51 | **−0.0383** | −0.0348 | −0.0460 | −0.0354 | −0.0592 |
| Omit 31 Mar | 1/15 | +0.1250 | +0.1250 | +0.1250 | +0.1250 | −0.1091 |

Continuing B changed measured closure in all 15 fast cases but the
saving in only six. The adjustment helped four, tied two and hurt nine
under either scoring. The identities changed. On 2111/2397 a 0.500 m
loss became a 0.039 m saving. On 2312/2609 a 0.032 m saving became a
0.186 m loss. Both include another marked series. Even among clean
openings, holding B flips 2115/2400 from −0.500 to +0.500 m and
2482/2194 in the opposite direction. B can affect individual scores.

| Replacement | Loss from B alone | Loss from A alone | Saving replacing both | Interaction |
| --- | ---: | ---: | ---: | ---: |
| Continue | −0.002365 | −0.001980 | +0.059750 | −0.002369 |
| Hold | +0.005132 | +0.169956 | −0.090024 | +0.027288 |

Loss in metres is observed saving minus substituted saving. Interaction
is observed minus the two single savings plus the joint saving. These
changes need not add because both the gap and the errors use absolute
values. Holding A reverses the sign, but continuing A preserves it.
Shared movement already underway can account for a positive score.

For each B separately, allow **any** endpoint between hold and continue.
The farther end from A gives the smallest saving. The closest point to
A gives the largest, including an interior point if B could reach A's
depth. Even choosing after seeing A gives **+0.041894 to +0.098491 m**
over the three dates. Without 19 March this range spans zero
(−0.062159 to +0.022736 m). These are bounds on constructed scores.
They give no sampling confidence or guarantee about future encounters.

## Who could be speaking?

The Dominica Sperm Whale Project recordings supply all three sources.
We checked [S01](../../SOURCES.md#s01-dominica-dialogues) openings,
[Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure
and pitch, and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
labels on overlapping material. The seven development dates gave
3,030 series, 17,053 marks and 2,686 usable prefixes. Four of 267
candidate links lacked a timing anchor. Removing 28 collisions, 12
short histories and 96 spacing conflicts left 127 pairs on 119a/b,
078a/c and 090a/b. No further losses to coverage. Shifting the chosen
offset bins by 1–10 s either way retained no links. Matching is
retrospective. Travel time and clock drift are unresolved.

Of 254 views, 250 had unique agreeing focal labels and four lacked a
match. We used the 53 pairs with exactly one corroborated focal tag
and one corroborated non-focal tag. Another series had a marked click
during the first two seconds on 17/53. A clear annotation window
cannot establish silence. Neither agreement nor two recordings rule
out copied marks, echoes, another caller or uncertain tag attachment.
Depth measures no horizontal distance. We cannot verify hearing.

As an ambiguity check the original 127 saved +0.023753 m. Keep the 53
directions and continue either tag on each of the 74 unresolved pairs.
Even the most adverse and favorable choices give **+0.002617 to
+0.038143 m**, or **−0.058575 to −0.005285 m** without 19 March.
This only bounds the choice of tag under those assumptions.

## What this rules out

The [earlier audit](../current/convergence.md#surface-floor-and-sample-bracketing-audit-2062)
separated the tags' contributions to closure. Here the pinned forecasts
can earn full credit despite different closure. A second implementation
took only T-49's 127 line pairs, reread the original tables and traces,
recovered the roles and scored future gaps directly. All 72 comparable
date and overall values agreed to nine decimals. It shares the linkage
and checks arithmetic on the same encounters. The rule stayed fixed.
The 72 comparisons cover 15 quantities on 53 pairs and three on all
127, each on three dates and overall.

Holding a tag in a calculation cannot show what either whale would
actually have done. A's measured trajectory could itself depend on B.
The history includes two seconds after onset and could absorb an early
response. To test response, use new synchronized pairs with source and
arrival independently verified, both tempos on several dates and a
forecast of **B's own movement** against its pre-arrival trajectory.
