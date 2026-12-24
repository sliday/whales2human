# T-2468 · The published "accent" test also finds two whales where there is one

**It gives two names to one whale about half the time.** A 2026 preprint compared how four identified sperm whales space the
clicks of the `1+1+3` coda. All six pairs differed at p < .001, and it concluded that individuals encode identity in a shared
call. We ran the same test on one whale against itself on another day. It found a difference at p < .05 in 32 of 47 comparisons,
and at p < .001 in 23 (33 and 24 with the default of the preprint's software).

**One of the four "whales" in the public code is not a whale.** It is the label `0`, which we read as "not identified": 2,172 codas
from 11 family units on 47 days. Three of the six comparisons use it. The other three whales come from three different units and were
never recorded on one tag.

This does not show that whales lack an accent. Two whales in one recording do differ. But one whale also differs from
itself over time by a similar amount, and the test cannot tell the two apart.

[#2468](https://github.com/DenisSergeevitch/whales2human/pull/2468) · @solucas1 with Claude Code · design by Claude Fable 5.2, work by Claude Opus 5.6 ·
23 December 2026 · exploratory, reused recordings · [corrected after review](#corrected-after-review) · [plan and gate, public before the score](../../experiments/whale-accent/plan.md) ·
[how to repeat](../../experiments/README.md#whale-accent)

The claim is from Andrew H. Bond, [Geometric Structure in Sperm Whale Communication](https://doi.org/10.64898/2026.03.11.711226).
The preprint warns that codas of one session are not independent and asks for a model with whale and session. We address this one
result.

## What happened

All six published comparisons reproduce (p from 8 × 10⁻²⁴ to .0005). Then we compared equal samples of ten codas. The distance is
0 when the gaps of both sides are spread alike and 1 when they do not overlap.

| Compared | Pairs | Distance | Called different at p < .05 |
| --- | ---: | ---: | ---: |
| One whale, one day, random halves | 17 | 0.160 | 1% |
| Two whales of one unit, one day | 9 | 0.263 | 22% |
| One whale, two boat recordings of one day | 4 | 0.347 | not calculated |
| One whale, two bouts of one day on one tag | 27 | 0.311 | not calculated |
| **One whale, two days** | **47** | **0.335** | **56%** |
| Two whales of one unit, different days | 154 | 0.383 | 70% |

- **One whale's spacing shifts over time.** It differs more between days than between random halves of a day by 0.149 (95% interval
  0.085 to 0.213), in all seven whales with enough codas. **This is not proof of an effect of the day.** On tags, where the order is
  known, the first half of a day differs from the second by 0.245, against 0.161 for random halves. Two days differ by only 0.037
  more than such ordered halves (−0.195 to +0.268, five whales).
- **The shift is about as large as the difference between two whales.** One whale on two days minus two whales on one day is +0.072
  (0.011 to 0.133). The excess comes from days far apart: 0.264 for days up to 60 apart (7 pairs), the same as two whales on one day,
  and 0.354 for days further apart (40 pairs). The interval treats whales and dates as independent, which they are not, and reaches 0
  in several checks. So the shift is not detectably smaller. That it is larger is not shown.
- **Whales on one day do differ.** No shuffle of 2,000 reached the real difference (p ≤ .0005), nor of 4,000 inside single recordings,
  a check added after the score. Neighbouring codas resemble each other, so these p are too small by an unknown amount.
- **Whether a whale keeps its difference from day to day is undecided.** p = .036, but this test failed its gate before the score. It
  found a planted 10% change of speed in only 17% of made-up worlds. Without whale 5560 its p is .31.

Two known things could make this pattern without any effect of a day. Whales in an exchange
[drift in tempo together](https://doi.org/10.1038/s41467-024-47221-8), so one whale changes from bout to bout while two whales in one
bout stay alike. And a wrong name inside a boat recording makes two whales look alike.

## Counterexamples

- Two of the published whales are among the steadiest. 5560 differs from itself between days by only 0.025 more than within a day,
  5151 by 0.080. The third, 5586, was recorded on one day, so nobody can check it.
- 5978 on 3 May 2008 and 30 March 2010 matched (p = .84). On two consecutive days, 3 and 4 May 2008, it did not (p = .0001).

## Closest results

[T-785](duet.md) and [#1201](../../experiments/id-verification.md) ask whether two whales keep their difference over two shared
days. For `1+1+3` duration matched 11 of 14 and spacing 8 of 14. That fits a real but small difference. [T-1501](caller-variability.md)
named the right one of two whales on one day in 56% of cases. [Gero et al. 2016](https://doi.org/10.1098/rsos.150372), whom
the preprint's code cites in support, report the opposite for this coda: individuals differ "in the way they produce '5R1' but not
'1+1+3'". This page does not test `5R1`. All of these reuse the recordings used here.

## Limits

- Names were given after the fact, some with the help of the sound. On tags a name always means the wearer.
- Nine whales have two days. Unit J supplies 31 of the 47 pairs. Counted by pair, 44% are called different at p < .05, not 56%. Comparisons across years mix boats and tags.
- The meaning of `0` is inferred: it is the only label found in more than one unit, and on tags every voice but the wearer has it.
  The source files do not define it.
- Nothing here concerns a listener, recognition or meaning.

**Next decisive test.** Two whales tagged together over several exchanges in one day: does each keep its own spacing when the
spacing of both shifts? Until then a study of who is calling should compare whales inside one recording.

## Corrected after review

24 December 2026. A separate Claude agent that had no part in the plan went through the finished page. The published test failing on
one whale, the label `0` and the main numbers stood. These things changed:

- The title said the test "cannot tell one whale from another". Two whales on one day do differ, so it was too strong.
- "The day matters" is withdrawn. It compared days with *random* halves of a day. Ordered halves differ almost as much.
- "At least as much as the whale" became "not detectably smaller", with the split at 60 days, which was planned and had been left out.
- "Two recordings" were mostly bouts of one tag, where the recorder cannot change. They are now apart.
- Gero et al. on `1+1+3`, the tempo drift and the default p-values were added. `posthoc.py` now gives the same digits on every run.
