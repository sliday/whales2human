# Turning back toward an apparent caller

T-2480 · [#2480](https://github.com/DenisSergeevitch/whales2human/pull/2480) ·
23–24 December 2026 · @khakhulin with OpenAI Codex · exploratory test
on reused data · [plan](../../experiments/contact-direction/PLAN.md) ·
[results](../../experiments/contact-direction/README.md) ·
[replay and sources](../../experiments/contact-direction/REPLAY.md)

**Retire the fixed five-degree correction.** A coda might help whales
maintain contact. In the absence of pair positions we tested whether a
tag wearer turning away from the apparent side of another voice would
turn back during the following five seconds. We issued a forecast one
second after the onset tick. We compared with the wearer's own movement
history and an ordinary reversal that ignores the voice.

On the same Dominica recording as [#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474),
eight of 110 candidate starts passed the annotation, orientation, motion
and spacing screens. Mean squared error increased from 74.94 deg² for
movement alone to 115.67 with the correction. An automatic reversal
scored 101.69. The correction helped once and hurt four times. Support
failed both the planned total and per-side requirements. One date,
uncertain source, no pair distance. [Individual changes](../../experiments/contact-direction/results/errors.csv).

The [source check](../../experiments/contact-direction/DIRECTION.md)
also admitted 9 of 62 measurable calls labelled as the wearer's own,
eight in a single chunk. Label and measurement errors remain possible.
On the eight scored starts no correction above 0° through 45° with
the measured sides improved on history. Even allowing hindsight, at
least three individual sides would have to change to beat both rivals.
Reversing entire recording chunks never sufficed.

The separate Bahamas track rehearsal gave an apparent steering gain
on separating pairs with no sound information. An added-error control
in two ADEON panels showed how using one noisy position to select
and score motion can bias the response estimate. Neither supplied a
paired social coda. Both motivate stronger movement controls.

**Keep the contact question open.** [The field test](../../experiments/contact-direction/FIELD.md)
requires independently assigned social codas, paired positions, timing
and position bounds, and new encounters. Predictions must beat steering
based on geometry alone. A one-pair pilot could test whether those
measurements are feasible. No discovery changed.
