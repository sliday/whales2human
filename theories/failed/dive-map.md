# Can a post-dive coda recover the profile of the preceding dive?

[T-2377](https://github.com/DenisSergeevitch/whales2human/pull/2377) · 23 December 2026 · @eugeneasib with OpenAI Codex · exploratory

**Failed prediction.** 13 of 69 dives had usable post-dive codas. Error 176.87 m with sound vs 134.57 m with movement, 117.36 m for the mean.

Could the first usable coda after a dive and the accompanying pose
describe the shape of the preceding dive? We measured mean depth in
each of four chronological quarters. For the wearer, take a complete
excursion at or below 20 m for at least 300 s, reaching 100 m depth.
Use the first eligible coda within 900 s of leaving that depth band,
before the next such dive. Evaluate after the coda and onset window.

On ten parent tags we found 69 complete dives. In the 13 represented
dives we found 213 eligible calls. We kept one per dive to avoid
weighting long exchanges more. The 56 unrepresented dives could lack
usable annotation. We evaluated six tags on five dates with five wearer
labels. We withheld each date and its wearers from training, leaving
only 8–12 examples for each fit. Errors average across quarters,
dives within tag, tags within date and finally dates.

Training-mean depth profiles gave 117.36 m error. Time since the end
of the dive, current depth and vertical speed gave 126.48 m. Adding
pitch, roll and heading gave 134.57 m. Adding click count, duration,
first and median intervals raised it to 176.87 m. Reversing the
predicted quarters gave 175.82 m. On sw061 sound helped by just .05 m.
On sw085 it raised error by 102.59 m. Removing sw061 from training and
evaluation left eight dives and a loss of 18.27 m from adding timing.

On choosing the true profile over the closest other dive in duration
on the same tag, the full model won 7/13 (55.33% by date and tag)
versus 8/13 (59.33%) with motion. Only 30 combinations of within-tag
rotations existed. In 25 the gain was at least as large as observed
(p=.8333). The .01 threshold was unattainable, and both 10% error
reductions failed. With so little training data, extra inputs may
themselves cost accuracy.

## Scope and reproducibility

This tests depth history only. There are no independent prey coordinates, communicated distances or verified responses. A single coda cannot test a longer display.

An independent dive segmentation and scikit-learn SVD refit reproduced the sample, all errors, the two retrieval rates and the largest-date sensitivity.

Test longer post-dive sequences on independent trips with measured prey positions and a tracked recipient.

Related to [#1671](https://github.com/DenisSergeevitch/whales2human/pull/1671) and [#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895) and [T-2368](https://github.com/DenisSergeevitch/whales2human/pull/2368). We reuse observations from [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) and [T-686](../../SOURCES.md#t-686-context-sources). The local [plan](../../experiments/dive-map/plan.md) preceded this score. [Plan on GitHub](https://github.com/eugeneasib/whales2human/commit/5fb0e42693100e3f2f81e61191c490fce6dfe511). Previous results and coverage were known. No untouched encounters.

[Files, credits and commands](../../experiments/dive-map/README.md) · [Scores by group](../../experiments/dive-map/result.json)
