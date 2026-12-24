# Plan · Does another whale's call wear away a caller's own pattern?

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · exploratory, on spent dates

## Question

A sperm whale tends to repeat the kind of coda it has just made. That habit beats most forecasts that listen to another voice ([map of the failed theories](../theories/failure-map.md)). Nobody here has asked how far back the habit reaches, or whether **another whale's call in between weakens it**. If it does, the other call matters to the caller even when nothing is copied.

Near relatives: [T-637](../theories/failed/second-attempt.md) compared the size of two gaps with and without a call in between, the [vowel test](../theories/current/vowel-switch.md) asked the same about click spectra, and #1111 (open) and #1443 (open) added the partner's last coda to the caller's last coda. None gave the caller its whole past.

## Data

[S01](../SOURCES.md#s01-dominica-dialogues) dialogue table, 13 dates in 2014–2015, all scored before by others. Caller numbers are trusted only inside one recording. A call seen on two tags of a date is scored once. One credited twice in one recording is dropped. Calls of 1 or 2 clicks are left out. 3,115 calls have an earlier own call. [S05](../SOURCES.md#s05-birth-encounter) cannot be a second test, because its numbers do not link one caller across calls.

**Kind** is the click count plus which gaps are long: a gap is long if it exceeds the geometric mean of the longest and the shortest, and a call whose longest gap is under 1.5 times the shortest is regular. Kinds with fewer than 10 calls are pooled as *other*, and calls above 10 clicks as *11+*. Tempo is ignored.

## Forecast

At the start of a call, the chance of each kind is its share among the caller's earlier calls in the recording, each with a weight, mixed with the kinds of the other dates. The models differ in the weights only.

| Model | Weight of an earlier call |
| --- | --- |
| last | only the previous own call counts |
| none | all own calls count equally |
| T | fades with time |
| TM | fades with time **and** with the number of other voices' calls since |
| TC | as T, and other voices' calls join with a smaller weight |

Every model may keep a part that never fades. Settings are chosen on 12 dates and scored on the thirteenth, in bits per call, with dates weighted equally.

## Predictions

1. **P1.** Memory fades: T beats none.
2. **P2.** It reaches past the last call: T beats last by at least 0.05 bits.
3. **P3, main. Wear.** TM beats T.
4. **P4, secondary. Pull.** TC beats T.

P1 and P2 hold if the held-out gain has p < .05 in an exact sign-flip test over dates. P3 and P4 are compared with 400 copies in which the other voices' calls are rotated in time inside each recording. This keeps who was there, how often they called and what they said, and breaks only the alignment. **Supported** means a fitted gain of at least 0.01 bits and p < .025. Anything else is **not shown**. The held-out gain is given beside it, and a supported result with a held-out gain of zero or less will be called unconfirmed.

## Can the test see it?

We planted known memories on the real timetable, before scoring any real kind (12 worlds each, 40 rotations).

| Planted | Wear found | Pull found |
| --- | ---: | ---: |
| No effect of others: fading in 20 s, 80 s or 2 own calls, with or without a different mix per recording (5 settings) | 0/60 | 0/60 |
| No effect of others, but both share a mood that changes every 30 or 120 s | 0/24 | 3/24 |
| Two calls by others cut the weight to 1/e | **12/12** | 0/12 |
| Four calls by others cut it to 1/e | 2/12 | 0/12 |
| Another's call weighs .1 of an own call | 0/12 | 4/12 |
| Another's call weighs .3 | 0/12 | 2/12 |

So a miss on P3 speaks against strong wear and not against weak wear. A miss on P4 says little, and a hit could be a shared mood.

**A question we dropped.** We first meant to ask if the habit fades with time or with the caller's own calls. The two are nearly the same thing here (r = .92), and planted worlds gave the right answer in about half of the runs. The number is printed without a verdict.

## Checks

- A second script without shared code recounts the targets and the scores at the chosen settings.
- It also compares directly how often a caller repeats its last kind with and without another call in between, at similar elapsed time in the same recording. This has a sign, while P3 can only find weakening.
- Leave out the best date. Report the seven development and the six later dates apart.

Limits known in advance: caller labels are retrospective, the table is a partial annotation, and a call in the table was not necessarily heard. No claim about meaning or intent.

## Added 24 December, after the result

This plan left out the settings that the program tries. @YevgeniyMovsesov had to guess them for a recount ([#2605](https://github.com/DenisSergeevitch/whales2human/pull/2605)). No result changes, these are the lines of [the program](call_memory.py) as it ran:

- **Chance of a kind** = (β · mix + weight of earlier calls of that kind) / (β + weight of all earlier calls). *Mix* is the share of the kind on each other date, with ½ added to every count, averaged over those dates. β is one of .05, .1, .2, .4, .8, 1.6, 3.2.
- **Fading** is exponential. The weight falls to 1/e after 5, 10, 20, 40, 80, 160 or 320 s, or never.
- **TM:** the weight also falls to 1/e after 1, 2, 4, 8, 16 or 32 calls of other voices since, or never.
- **TC:** a call of another voice counts 0, .03, .1, .3 or 1 times as much as an own call.
- **The part that never fades** is 0, .03, .1 or .3 of the weight.
- A date is scored if it has 20 such calls or more.
- The model over own calls since (K), reported beside these, falls to 1/e after .5, 1, 2, 4, 8 or 16 calls, or never.
