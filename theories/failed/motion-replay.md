# Does a five-click coda trace the last 25 seconds of movement?

[T-2371](https://github.com/DenisSergeevitch/whales2human/pull/2371) · 23 December 2026 · @eugeneasib with OpenAI Codex · exploratory

**Failed prediction.** 74 spaced codas over six dates. Past similarity .150 vs .134 after shifts, p=.0964. Future −.077 vs −.064.

A strong replay would put the longer gaps at the larger movements.
For each five-click coda, compare its four gaps with changes of heading
and depth in four equal bins. Score the preceding 25 s and repeat for
the 25 s starting at onset. This tests the ordering of movements in the
wearer, unlike a single interval or a turn after a call. No model was fit.

Of 635 parent codas, 530 had five clicks. Of those, 457 passed both
end screens, 75 survived 50 s spacing within tag and 74 on seven tags
had a second row available for rotation. Give each date equal weight.
The past score .150 exceeded the reversed reading −.119. But rotating
whole codas within tag still gave .134 on average. In 481 of 4,999
draws the better of past and future reached .150. The .016 excess
missed .10, and p=.0964 missed .01. The future excess was −.013
(p=1). Both comparisons use the larger shifted score on each draw.

On sw078 the past score was −.201. On sw100 it was .630 from only
two cases. Dropping the largest date, sw061, left a .018 past excess.
With all 457 overlapping cases the excess was .0014 (p=.4026).
A stereotyped rhythm and motion can match even after time shifting.

## Scope and reproducibility

Shifts can mix phases of a dive. The future window includes the call. A match would not demonstrate memory, planning or a listener.

An independent reader rebuilt the sample from the two CSV files and native sensor arrays. It agreed on 74 cases, both scores and 481 exceedances.

Test time order on new dates with many isolated movements per tag.

Related to [#207](https://github.com/DenisSergeevitch/whales2human/pull/207) and [#1938](https://github.com/DenisSergeevitch/whales2human/pull/1938) and [T-2368](https://github.com/DenisSergeevitch/whales2human/pull/2368). We reuse observations from [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) and [T-686](../../SOURCES.md#t-686-context-sources). The local [plan](../../experiments/motion-replay/plan.md) preceded this score. [Plan on GitHub](https://github.com/eugeneasib/whales2human/commit/35c98f7ff20f3d2c2ea77f5ab08ee02ad96bf4b3). Previous results and coverage were known. No untouched encounters.

[Files, credits and commands](../../experiments/motion-replay/README.md) · [Scores by group](../../experiments/motion-replay/result.json)
