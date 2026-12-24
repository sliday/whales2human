# T-2461 · Five minutes from the last click to upright rest

**No recorded exception, little basis to forecast.** Across eight tags, no listed coda by a possible other whale ended in the five minutes before any of 31 upright rests. Of 11 comparable moments without a recent mark, only one preceded a rest. By that point the whale had already left the surface.

@Shalimov04 with OpenAI Codex · [#2461](https://github.com/DenisSergeevitch/whales2human/pull/2461) · [Plan](../../experiments/return-to-rest-plan.md) · [Replay](../../experiments/README.md#five-minutes-before-rest) · exploratory check on reused observations.

## Does grouping conceal a counterexample?

[PR #2447](https://github.com/boris-timofeenko/whales2human/blob/824adaaa96c578e270755fcc7a9a88c61591a992/theories/current/silent-sleep.md) reports no calls marked **in** upright rests. It also suggests that a whale that has just heard a call is unlikely to start resting. Its [program](https://github.com/boris-timofeenko/whales2human/blob/824adaaa96c578e270755fcc7a9a88c61591a992/experiments/silent-sleep/score.py) gave rounded minutes to a **run** of rests. Since the animals sometimes came up to breathe and calls were marked in the break, I checked each return separately. [T-1621](asleep.md) already describes those breaks.

- Same 31 spans, 31,028 seconds. We recovered 994 marks in the shallow comparison. Zero marks fell in a rest, also zero using exact times without restricting depth.
- No coda start in the preceding 300 seconds for any of the ten first rests or 21 returns. The closest was 308.771 s before the first rest of 090a. Its last click was **307.55024 s** before the label. This was a wearer mark, line 2141 of [S19A](../../SOURCES.md#s19a-retagged-deployment), counting the header.
- Among potential **other** whales' calls, line 2140 was closest, **312.54715 s** before second 13494 on 090a. Between rests on 090b, line 2437 still ended 427.63 s before the next start. These are gaps recorded on the possible recipient's tag. Neither receipt by the animal nor the identity of the other caller is independently verified.

## Earlier behaviour and a comparison

We made the forecast at the last click recorded on B. Of 1,472 rows there were 541 wearer calls, four unusable trains and 26 without the required buffered wear and follow-up. In the other **901** there was no upright start in the next five minutes. The planned two-tag check of exceptions therefore had no cases. The naive forecast of another rest after a recent steep spell had 323 false alarms. Always predicting no onset would be correct on every one of these selected rows even without the sound.

| Dominica date | Rest starts on tags | Other-call forecasts | False alarms from past posture | Spaced calls | Eligible | Matched | Controls followed by rest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 Apr 2014 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 19 Mar 2015 | 6 | 117 | 30 | 5 | 5 | 3 | 0 |
| 26 Mar 2015 | 4 | 224 | 176 | 11 | 8 | 4 | 0 |
| 31 Mar 2015 | 10 | 420 | 55 | 21 | 6 | 2 | 0 |
| 10 Apr 2015 | 10 | 140 | 62 | 6 | 2 | 2 | 1 |

**Two challenges planned after seeing the zero.** First I moved the outcome to [departure from the surface](../../experiments/asleep/check.py) for those rests. There were 31 distinct departures by tag. Again none within 300 s. The nearest after another's mark was 311.54715 s (090a, line 2140).

Second I spaced predictions five minutes apart per tag, then matched time, depth, recent depth change, pitch and previous steep spells. Of 43 spaced calls, 21 were in the time and depth range, 11 had a control, all distinct. Results were **0/11** after calls and **1/11** at controls. The one control, second 10556 of 100b (matched to line 2971), preceded the upright label at 10683. Yet the departure had occurred at **10550**, six seconds earlier. Dropping 10 April leaves no control onset. Dropping any other date leaves one. The follow-up required control onsets on three dates for a lead.

The two probes were written down [before their own scores](../../experiments/return-to-rest-plan.md#additional-checks-fixed-after-the-first-count--24-december-2026). An independent reconstruction from pressure, pitch and the coda rows checked all 31 starts, 31 departures, 901 forecasts, 323 false alarms and 11 control selections.

## Limits and an open test

[S06](../../SOURCES.md#s06-depth-and-posture), [S19A](../../SOURCES.md#s19a-retagged-deployment) and [S1821W](../../SOURCES.md#s1821w-wear-estimates) describe the same recordings. Tags can cover one encounter and an animal can recur across dates. Windows overlap heavily. The gap between a mark and a retrospective posture label is not a reaction time. Tags can [miss whole exchanges at the surface](deaf-surface.md). A gap in a catalogue does not establish quiet.

On independent dates, mark all audible codas blind to depth. Establish two callers separately, require B still at the surface at forecast time and compare five-minute rest departures at similar points of its breathing cycle with and without an independently verified arrival. The timing observation here gives no evidence that a coda delays rest.
