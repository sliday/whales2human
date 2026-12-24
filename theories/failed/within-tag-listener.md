# T01 · The within-tag listener test is inconclusive

**This test could not separate the tempos.** After a non-wearer's fast
five-click opening the tagged whale did not depart, and after slower openings it
rarely did either — but the whole positive signal is two dives on one date, and
under the test's own shuffle, zero fast departures has probability **0.56**. The
design records only the tagged whale's movement, the departures are too few, and
the caller's own behaviour was never measured. The correct verdict is
**inconclusive**, not "no listener effect". The earlier version of this page
called it a negative result and credited the whale's prior motion with
explaining the departures; both claims are withdrawn below.

[T01](../current/dive-intention.md) asks whether one whale's fast five-click
opening helps predict the other one's departure. [W02](../../discoveries/dive.md)
showed the caller's fast opening predicts the caller's own long dive (19 of 20
versus 2 of 25). This test moved the endpoint to a different animal, on the
same recordings, without measuring the caller.

## What was tested

The tagged whale's own pressure trace records its movement, and nearby
non-tagged voices are recorded on the same tag. Each non-tagged call with at
least five clicks was a cue. The tagged whale had to be at or below 10 m at the
cue's fifth click. It departed if its depth passed 30 m within 60 s. Cues whose
fifth click fell inside another call on the same recording were set aside
(144 of 475). The measurement choices are recorded in the
[plan's refinements](../../experiments/t01-listener-plan.md).

**Corrected primary result.** The first version grouped shared encounters only
within one tag and reported "none found". The maintainer's 2026-12-22
recomputation found that the same physical call can be recorded on two tags of
one date. Among the screened cues, 12 pairs match on every opening gap within
2 ms at a near-constant first-click offset per tag pair (sw090a/sw090b: 10
pairs near −1449.76 s, sw078a/sw078c: 1 pair, sw119a/sw119b: 1 pair; examples
rows 2170/2455 and 1396/1509). Keeping one view per pair:

| Opening | Departs within 60 s | Stays |
| --- | ---: | ---: |
| Under 0.5 s (fast) | **0** of 58 | 58 |
| At least 0.5 s | **5** of 261 | 256 |

All five departures are on 2 March 2015, on tag sw061b, and all five follow
slower openings.

## The prior-motion explanation is withdrawn

Forecasting "the whale stays" on every cue scores **314 of 319**. The prior-motion
rule (descent speed ≥ 0.9 m/s in the five seconds before the cue) scores
**315 of 319** — it flags exactly one cue, row 223, which did depart, and misses
the other four departures. The sound forecast scores 256 against a within-tag
expectation of 257.07. The earlier claim that the whale's own motion "explained
its departure better than the sound did" compared 327 with 266 on the
uncorrected 331-cue set without the trivial baseline; against always-stays the
motion rule adds one cue. That is not an explanation. The comparison shows the
opposite: departures are so rare that every baseline scores near the ceiling,
and none of the three forecasts separates the tempos.

## The five departures are two dives

Rows 932, 935, 938 and 940 are four cues that precede **one** crossing at
17,404.60 s, as [the one-minute test already shows](../current/one-minute-departure.md).
The wearer had already tilted down before their first clicks (−7.5°, −12.5°,
−25.4°, −33.1° pitch), so the apparent "response" may have been underway
[F02](descent-command.md) style. Only row 223 marks a second, separate
dive. Two events cannot estimate a tempo effect.

## No power on the only date with departures

On sw061b, 12 of 112 screened cues are fast and all 5 departures are on slower
openings. Under the test's own within-tag shuffle of fast labels, the
probability that no fast cue departs is **C(100,5)/C(112,5) = 0.5612**. The
observed pattern is unremarkable by construction. With departures limited to
one date and one instrument, no score here can distinguish the tempos in either
direction.

## What this adds

- The within-tag design is exhausted for this question: it cannot observe the
  caller's departure, the recipient's movement history is confounded with the
  departure (the four tilt-down cues), and the positive count is two events.
- The two-tag test in [dive-intention](../current/dive-intention.md) stays open
  and needs synchronized clocks, independent source assignment and encounters
  with more departures on more dates.
- No launch finding changed. The row this page previously held in the README
  discovery table is removed: it claimed the fast opening "tracks the caller's
  own departure", which this test never measured. W02 remains the caller result.

**Original score before the overlap screen (kept visible).** Fast **0 of 92**
versus slower **6 of 383**, all six departures on 2 March 2015 on sw061b.
Sound matched on 377 against a within-tag expectation of 378.05. The screen
does not change the verdict, because the verdict is inconclusive.

[Sharma et al. dialogue records](../../SOURCES.md#s01-dominica-dialogues) ·
[Jacobs et al. sensor data](../../SOURCES.md#s06-depth-and-posture) ·
[W02](../../discoveries/dive.md) · [The open question](../current/dive-intention.md) ·
[Experiment](../../experiments/t01-listener.py) · [Plan](../../experiments/t01-listener-plan.md)