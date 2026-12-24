# Does roll reverse the turn associated with the same rhythm?

[T-2372](https://github.com/DenisSergeevitch/whales2human/pull/2372) · 23 December 2026 · @eugeneasib with OpenAI Codex · exploratory

**Failed prediction.** 224 codas on seven dates. Interaction error 9.12° vs 8.94° additive and 8.27° holding direction.

A mirrored movement code should let the same pause pattern predict
different turns on opposite rolls. Only the attributed caller was
tracked. We compared models for the signed change from the onset
orientation to 8–10 s after onset. We used the completed coda.
Each test fold excluded its entire deployment date and every test
wearer's other recordings. The date, tag and within-tag means have
equal weights at their respective levels.

Of 635 parent calls, 513 were labelled 1+1+3. There were 490 with
usable follow-up. The 10–90° pre-call roll filter left 224 on eight
tags and six ID labels, 106 positive and 118 negative. Nearby windows
can overlap. The signed turn was defined in the sensor frame.

The movement model alone gave 8.78° absolute angular error.
Adding timing gave 8.94°, then allowing different timing slopes by
roll sign gave 9.12°. This last step helped on 3/7 dates. For sw061
it raised error from 10.44° to 12.22°. Of 1,999 shifts of whole
acoustic feature rows within tag and roll sign, 1,108 gave as much
gain (p=.5545). The gain of −.187° missed +2° and the .01 threshold.
The central 95% of shifted gains spanned −.526° to +.173°.

Removing sw061 from fitting and scoring left 143 rows and changed
the gain to +.576°. Restricting to the five tags with both roll signs
left 205 rows and a gain of −.031°. Neither rescues the prediction.

## Scope and reproducibility

Roll can be part of a turn already under way. The shifts need not preserve dive phase. A caller's turn cannot establish that a listener interprets a gesture.

A separate feature extraction and scikit-learn SVD refit on the same parent selection reproduced the four errors, three wins and both sensitivities.

Test the interaction on balanced left and right movements on new dates.

Related to [#31](https://github.com/DenisSergeevitch/whales2human/pull/31) and [#1908](https://github.com/DenisSergeevitch/whales2human/pull/1908) and [T-2368](https://github.com/DenisSergeevitch/whales2human/pull/2368). We reuse observations from [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) and [T-686](../../SOURCES.md#t-686-context-sources). The local [plan](../../experiments/roll-and-rhythm/plan.md) preceded this score. [Plan on GitHub](https://github.com/eugeneasib/whales2human/commit/4c6f0f8e4bce0198f043c70fa811fc45c944436a). Previous results and coverage were known. No untouched encounters.

[Files, credits and commands](../../experiments/roll-and-rhythm/README.md) · [Scores by group](../../experiments/roll-and-rhythm/result.json)
