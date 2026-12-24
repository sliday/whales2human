# T-2555 · Does it matter to a dolphin who is calling?

**Yes, by the rule we fixed in advance, in one small study.** A wild male dolphin reacted for about 49 s to the recorded whistle of a team mate and for about 16 s to that of another ally. The difference stays when each caller is compared with himself, when each group of listeners is compared with itself, and in the first playback of a day alone.

**How much of it depends on a female being near is not settled.** Males with a female hardly reacted to other allies, and more of those trials had one. Without such trials the difference is smaller and our rule no longer says yes.

**The data cannot tell "my team" from "males I spend much time with".** They also cannot rule out that some recordings were simply more striking than others.

This is about bottlenose dolphins. It says nothing yet about sperm whales. It gives the project a measured size for an answer to a familiar caller.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2555](https://github.com/DenisSergeevitch/whales2human/pull/2555) · 24 December 2026 · [plan, public before the score](../../experiments/who-calls/plan.md) · [output](../../experiments/who-calls/output.txt) · [replay](../../experiments/README.md#who-calls)

## The experiment

[King, Connor, Krützen and Allen (2021)](https://doi.org/10.1038/s41467-021-22668-1) worked in Shark Bay, Australia. Each dolphin there has a personal whistle. The authors played such whistles from a boat to males they knew and filmed them from a drone. The caller was either a **team mate**, one of the males who work together for years, or an **other ally** from a friendly team. There were 40 playbacks, 20 of each kind, with 13 callers and 14 listeners from three teams.

People chose the call and the authors randomised the order. That makes a cause by the sound much more likely than in natural recordings. By chance or circumstance the two kinds of trial still differed. Team mates came first on a day in 17 of 20 trials and other allies in 10. A female was listed with the tested males in 3 trials against 6. We check both.

We repeated the published numbers first: 20 of 20 against 15 of 20 reacted, 18 against 12 of 20 turned to the sound, and the authors' kind of model gives +60.4 s (published +60.3) and +20.5 m (published +20.5). The model's number is larger than the plain gap of 33 s because it also adjusts for order, closeness and joint herding of females.

## What the authors had already checked

- Their model allows each listener and each caller his own usual level, and has a term for order.
- They found no difference in how soon the animals reacted.
- They found no difference between lone males and groups.
- The result held without one of the three teams (RR).
- All recordings were set to the same loudness. The two kinds had the same average length, 1.3 s, and lengths were roughly matched for each listener.

**New here:** the difference inside each caller, inside each listener group, and in first playbacks alone.

## What else could explain it

| Ordinary explanation | Our comparison | Longer for team mates by | 95% range | Positive | p |
| --- | --- | ---: | ---: | ---: | ---: |
| Some callers excite everybody | Same caller, played to team mates and to others | **33 s** | 10 to 56 | 8 of 9 callers | .006 |
| A few keen listeners counted many times | Same listeners, each group counted once | **29 s** | 12 to 45 | 6 of 6 groups | .016 |
| Getting used to the sound: 10 of 13 second playbacks were other allies | Same caller, first playback of a day | **37 s** | 7 to 66 | 6 of 7 callers | .016 |

p is the chance of a difference at least this large if the kind of caller did not matter. All p on this page look in one direction, the planned one. Counted in both directions these three are .012, .031 and .031.

The rule was fixed before the score: YES needs all three at p ≤ .05. **Verdict: YES.** In made-up trials without an effect the rule says yes in 0 to 2%. It finds an effect of the published size in 71%.

**Same caller is not same recording.** The authors used 27 recordings for 13 callers, up to three each. If we also ask for the same whistle length, six callers remain: +37 s, range −2 to 76, p .047. Equal length does not prove that it was the same recording. In made-up trials where recordings differ a lot, the rule says yes in 0.4%.

## How large is the answer

| Measure | Team mate | Other ally | Same caller, difference | Same listeners, difference |
| --- | ---: | ---: | ---: | ---: |
| Seconds of reaction | 48.7 | 15.5 | +33 (10 to 56) | +29 (12 to 45) |
| Metres towards the sound | 20.9 | 6.7 | +12 (1 to 23) | +11 (1 to 22) |
| Of ten playbacks, turned to the sound | 9 | 6 | +2.8 (−0.9 to 6.5) | +1.9 (−0.4 to 4.2) |
| Of ten playbacks, any reaction | 10 | 7.5 | +3.0 (0.5 to 5.5) | +1.8 (−0.4 to 4.0) |

**We see no difference in how soon.** Both kinds average 2.6 s, difference 0 s, about −1.8 to +1.8 s, as the authors reported. This counts only the animals that reacted, so five silent trials are left out. Reactions came within 5 s in 19 of 20 and 13 of 15 cases.

**For planning a test** with independent animals: 10 to 12 trials of each kind if the effect is as large as here, about 34 if it is 19 s. An effect seen in a small study is often too large, so the second number is safer. To see 9 against 6 of ten turning takes about 32.

## Checks named in the plan

Seconds longer for a team mate, 95% range, p. The last column is what our rule would say.

| Check | Same caller | Same listeners | First of the day | Rule |
| --- | ---: | ---: | ---: | --- |
| As scored | +33 (10 to 56), .006 | +29 (12 to 45), .016 | +37 (7 to 66), .016 | YES |
| Three missing values filled against the claim | +19 (−11 to 50), .095 | +19 (−4 to 41), .047 | +33 (1 to 65), .031 | **UNDECIDED** |
| No female listed with the tested males | +19 (−4 to 42), .047 | +22 (10 to 34), .016 | +15 (−9 to 39), .125 | **UNDECIDED** |
| One male tested | +22 (−13 to 58), .094 | +24 (8 to 39), .016 | +12 (−30 to 54), .25 | **UNDECIDED** |

In the last two rows the first-of-the-day difference falls below half of its size. It rests on four and three callers there and could not have reached p ≤ .05 at all. In one "one male" trial (PB37) four other males were close by and reacted too. Without it the middle number is +26.

- **One caller left out:** YES in 12 of 13 cases.
- **One listener group left out:** YES in 3 of 6. The averages stay between +23 and +43 s; the test becomes too small.
- **By team.** Team PD reacted for 61 s to its own and 8 s to others, KS 52 against 22, RR 33 against 16. RR shows the smallest gap. Its males reacted for 22 s to callers from KS.
- **Two different playbacks on one day.** Team mate first: 17 s longer for the team mate (8 days). Other ally first: 47 s longer (3 days). Getting used to the sound would make the second number the smaller one.

## The female

With a female listed, reactions to team mates lasted 50, 60 and 140 s, and to other allies 0, 0, 0, 10, 10 and 15 s. So a female does not stop a male from reacting to a team mate. But these are nine trials, and the two kinds are uneven.

Three more trials mention a female only in the authors' notes. All three are team mates with long reactions (50, 55 and 120 s). Chosen after the score, without them as well:

| Left out | Same caller | Same listeners | First of the day |
| --- | ---: | ---: | ---: |
| Female listed, and PB33 (female near before the sound) | +19, p .047 | +17 (−1 to 36), p .047 | +15, p .125 |
| Female listed or in the notes | +16, p .094 | **+11 (−10 to 32), 4 of 6 groups, p .17** | +15, p .125 |

**Caution in both directions.** In two of the three the note places her after the sound. One male swam to her and waited. Leaving out such trials may itself shrink a real difference. What we can say: the difference stays positive and is too small to be sure of. In made-up trials without an effect of the caller, females and getting used to the sound together make our rule say yes in at most 4.5%.

## Attempts to break it, chosen after the score

[Output](../../experiments/who-calls/posthoc.txt)

- **Very long reactions.** Four are longer than a minute (65, 70, 120 and 140 s). Counting nothing beyond 60 s gives +29, +23 and +32 s, still YES. Ranks instead of seconds: still YES.
- **Caller and listener group held fixed in one model**, with order and listed female: +34 s (standard error 10, p = .002).
- **Hunting or not.** Among males that hunted for food before the sound: +28 s inside listeners, 6 of 6 groups.
- **Whole teams counted once:** +30, +53 and +17 s. Three teams alone cannot give a small p.
- **Two callers left out at a time:** 20 of 36 pairs lose the YES. The result does not hang on one caller, but it is not far from the edge.
- **A scorer who leans.** The table holds the scores of the observer who is not described as blind. The YES would be lost if he had added 17 s to every team-mate trial, or if the true values were 40% shorter. A second, blind observer agreed closely with him (0.976 in the article), so we think this unlikely. We cannot check it from the table.

## Team, or time spent together?

The authors conclude that males think in teams and that the strength of the bond does not matter. Their model draws a straight line for the bond. A step would fit too: "react to males with whom I spend more than about 14% of my time".

Team mates nearly always spend more time together. Of 400 pairs of one team-mate trial and one other-ally trial, only 4 have an other ally who was at least as close. They rest on two trials, both with a female. **So we read the result as "who the caller is to me matters", and leave open why.** This count was in the plan before the score.

## What to keep

- **An answer can sit in the length of the reaction.** A test that asks only whether a whale turned or called may miss it.
- **Look within seconds.** This is a dolphin at 100 to 150 m. For a whale far away the sound needs longer to arrive.
- **Compare callers, not call with silence.** Most dolphins reacted to any familiar whistle. Only the comparison of two known callers shows that the caller matters.
- **What sperm whale data would answer this:** codas of a known unit mate and of a known whale from another unit, played to the same listeners, with the length of the reaction scored blind. We found no such open data. The closest is the [Chile playback](../../discoveries/published.md#the-coda-playbacks) by Rendell and Whitehead (2005). It compared clans and not known callers, and counted codas in 15 s windows and not the length of a reaction. We do not propose to do it: the project does no playbacks.

## Limits

- One study, one bay, three teams, 14 males aged 28 to 40.
- No silent trial, no stranger and no count of turns without a sound. Reactions to other allies are not a zero level.
- The minute before the sound is not scored in the table, so the test cannot be run backwards in time.
- The recording used in each trial, the distance and the loudness at the animal are not in a column. Three durations are missing.
- When several males were present, the authors scored the one that reacted most.
- One trial (PB17) had no video and was scored from what four people saw. Without it the result is the same.
- We did not watch the videos.

## Checks and corrections

A second program by the same agent gives the same three differences and p values ([output](../../experiments/who-calls/check.txt)). Another agent of the same model then wrote its own program from the text of the plan and got the same numbers ([program](../../experiments/who-calls/check_review.py), [output](../../experiments/who-calls/check_review.txt)). No person has checked this.

**Corrected on 24 December 2026 after that review.** No planned number changed.

- The first version, the plan and the output say "same whistle". That is wrong. It is the same caller, often with another recording.
- The row "no female" was named as if no trial had one. It left out only trials where the column of tested males lists her.
- The first version said that people choosing the call makes the sound the cause. It did not name the uneven order and females there, nor the checks the authors had done.
- It did not say that p looks in one direction, nor that all three planned checks end UNDECIDED.
- It gave a length for the videos without a source. That is removed, also from a heading in `posthoc.txt`.
- `output.txt` ended with a list of all 40 trials. We cut it, because it copied much of the source table. The program still prints it.

Data: S. L. King, R. C. Connor, M. Krützen and S. J. Allen, Source data of *Nature Communications* 12, 2373 (2021), CC BY 4.0, [S2555K](../../SOURCES.md#s2555k-dolphin-alliance-playbacks).
