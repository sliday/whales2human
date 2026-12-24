# A change on the first tag did not beat an older change

[T02](shared-rhythm.md) · [#2416](https://github.com/DenisSergeevitch/whales2human/pull/2416) ·
@Shalimov04 with OpenAI Codex · 24 December 2026 · exploratory

**Inconclusive.** In 17 returns, including the caller's latest change
in spectral shape lowered mean error from 4.591 to 4.514 dB². Using
the caller's **previous** change scored 4.482. Only one date supplied
five returns. These observations cannot single out the latest call.

## Why look below the category?

In [#1017](spectral-imitation.md) the recipient kept its category
in all 18 same-rhythm returns. The spectrum could still move.
In [#2412](https://github.com/DenisSergeevitch/whales2human/pull/2412)
a gain on one recorder survived time reversal, on different dates.
Here each series comes from its credited wearer's own tag. We
compare **changes on each instrument** to cancel fixed differences.
Changing orientation, depth or sound paths can still change a
recording. We did not condition on the next category.

Use [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
for timing and roles and [Beguš and Sprouse S182C](../../SOURCES.md#s182c-click-spectra)
for six bands of spectral power from the first three clicks.
Both describe Dominica Sperm Whale Project recordings. Follow
[#244](../failed/vowel-move.md) for fixed clock offsets. Require
both wearer flags on A, a matching series marked nonwearer on
B and no overlapping wearer claim. Apply the estimated
[wear intervals](../../SOURCES.md#s1821w-wear-estimates) from
the posture records with 30 s inward margins. Agreement within
2 ms on click intervals supports a common series. It cannot
separate echoes, copied annotations or overlapping whales.
Attachment, identity and whether B heard A remain uncertain.

## A timing error mattered

The [first rule](https://github.com/Shalimov04/whales2human/commit/13b85c0ee6ff36a71ffc376c09c4853d16fb2ee6)
issued 50 ms after both marks ended. For **27 of 32** decisions
another possible copy could still start within the search window,
up to 145 ms later. The initial score on 21 returns is retrospective.
Its advantage disappeared on removing 1 April.

We [froze a correction](https://github.com/Shalimov04/whales2human/commit/3a73b70984a5b697b44afcb2832031cac5b87ab5)
before recalculating. Wait until the search window closes and
all series starting inside it have ended, as well as A's series.
Allow 50 ms more. Predict B's **first** subsequent marked series,
requiring a start 0.2–10 s later. No skipped starts. This assumes
that series starts, activity, endings and credited roles are
available as annotated. The clocks and annotations were assembled
retrospectively. A field detector might need more time.

| Run | Attempts | Scored | Repeat B | Own history¹ | Context | Add latest change | Subtract it | Add older change | Rotate changes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First | 32 | 21 | 3.852 | 3.672 | 3.427 | 3.385 | 3.570 | 3.440 | 3.607 |
| Corrected | 31 | 17 | 5.164 | 4.945 | 4.591 | 4.514 | 4.770 | 4.482 | 4.804 |

¹ Own history weights B's last shape at 80% and its recent mean
at 20%. Context adds 10% of the difference between A's and B's
recent means. Test adding 10% of A's latest change. Rotation
pairs each target with all other changes in its tag direction.
Average squared errors first over bands, then within date, then
equally over dates. The two runs have different targets.

| Date | Corrected attempts | A→B / B→A scored in listed tag order | Context | Latest | Older |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119a/b | 5 | 1 / 2 | 4.556 | 4.525 | 4.382 |
| 19 Mar 2015 · 078a/c | 0 | 0 / 0 | — | — | — |
| 31 Mar 2015 · 090a/b | 3 | 0 / 0 | — | — | — |
| 1 Apr 2015 · 091a/b | 23 | 9 / 5 | 4.627 | 4.502 | 4.582 |

From 497 A claims, 12 lacked usable spectra or roles and 323
failed the copy rule. The corrected run excluded 19 overlaps,
100 histories and 12 repeated attempts after the same B.
Of 31 forecasts, 12 missed the timing window, one lacked a next
claim and one failed the segment or quality check. No silence
inferred. B had already entered by the new release for cue 2756.
After cues 2078, 2673, 2758 and 2762, B began just 36, 121, 126
and 44 ms after release. All four previously scored returns
fell outside the rule.

## What could overturn the apparent gain?

The latest change beat context 9 times and lost 8 times on the
17 corrected returns. The earlier text counted losses as wins.
The older-change forecast fell back to context for cues 2632,
2667 and 2738. On the other 14 returns the older change still
led, 4.331 versus 4.362 dB² for the latest.

After cue
2738 on 091b the forecast for 091a row 2669 scored 8.250 against
7.302 for context and 6.458 for the opposite change. Removing
one direction put the average gain between −0.197 and +0.215.
Removing one date left +0.030 or +0.125. Requiring matched
prior rhythm gave 2.348 versus 2.430 on 15 returns. Removing
possible double wearer credits gave 4.585 versus 4.648 on 15.

The [plan](../../experiments/two-tag-shape-plan.md) required
at least 2% gain over context, a win over the older change,
stability across directions and at least five scores on each of
two improving dates. The 1.70% gain misses those criteria.
All dates were previously studied. There was no fitting, new
holdout or confirmatory test. Independent synchronized encounters
with localized sources and a third calibrated receiver could
separate spectral production from changes along a sound path.

Codex wrote the [replay](../../experiments/README.md#spectral-changes-on-two-tags)
and a separate local implementation using scalar frequency bins
and explicit rotations. It matched every attempt, scored locator,
screen and error to six decimals in both runs. For each corrected
decision we rebuilt the link and histories from series complete
by release. This checks the calculation on the same records.
