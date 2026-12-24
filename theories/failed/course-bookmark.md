# Do wearers return to a marked heading after a large turn?

[T-2376](https://github.com/DenisSergeevitch/whales2human/pull/2376) · 23 December 2026 · @eugeneasib with OpenAI Codex · exploratory

**Inconclusive.** 17 pairs over two dates. Two returns after codas vs four at matched times. Equal-date error 39.06° vs 38.67°.

If a coda marks a direction for later use, we might see a return
to the same wearer's original orientation within 15° after a turn
of at least 45°. This comparison conditions on a subsequent turn,
so it does not predict an excursion at call onset. We used the
moment of the coda and control times matched on the same tag for
depth, initial motion, size of excursion and time separation.

Among 635 parent calls, 92 had a qualifying excursion with usable
coverage. Of those, 75 had no eligible control left under the
distance, movement and no-reuse rules. The 17 matched pairs came
from only two dates and two wearers.

- On sw085a, 2/13 returned after a coda versus 1/13 controls. Mean
  angular errors were 52.20° versus 57.68°.
- On sw090a, 0/4 returned after a coda versus 3/4 controls.
  Errors were 25.92° versus 19.65°.

Weighting dates equally gave 7.69% versus 41.35% returns. The
difference of −33.65 points is sensitive to the four-pair date.
With two dates the one-sided sign test has only four assignments
(p=.75, also .75 grouping by wearer). The planned .01 threshold was
unreachable. On keeping pairs separated by at least 130 s only
four remained, with one return on each side. The continuous errors
then favoured the marked times, 30.65° versus 42.26°. This small
and selected subset cannot resolve the question.

## Scope and reproducibility

Unmarked control times may contain missed calls. The same body direction need not imply a return to a place, or a remembered target. The analysis does not measure intention.

An independent reconstruction of the control grid and greedy matching reproduced eligibility, all 17 pairs by count and the two return totals.

Seek separated, fully observed excursions with matched controls across at least seven independent dates.

Related to [#1235](https://github.com/DenisSergeevitch/whales2human/pull/1235) and [#1482](https://github.com/DenisSergeevitch/whales2human/pull/1482) and [T-2368](https://github.com/DenisSergeevitch/whales2human/pull/2368). We reuse observations from [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) and [T-686](../../SOURCES.md#t-686-context-sources). The local [plan](../../experiments/course-bookmark/plan.md) preceded this score. [Plan on GitHub](https://github.com/eugeneasib/whales2human/commit/3215258b537b152d1e5967351acd5f561e18ea1d). Previous results and coverage were known. No untouched encounters.

[Files, credits and commands](../../experiments/course-bookmark/README.md) · [Scores by group](../../experiments/course-bookmark/result.json)
