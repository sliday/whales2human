# Frozen prediction for a paired recording

No recording from the proposed archive has been accessed. This is a local,
prospective specification written before the rehearsal. It is not a public
preregistration. It does not assume the 1991 episode involved associates,
social codas or a contact-maintenance exchange.

### Data required

Independently identified A and B, a synchronized and calibrated pair of
horizontal tracks, known time base, coverage for at least 20 s before and
10 s after the decision, and coda onsets independently attributed to A.
Independent analysts must identify the source and the tracks without using
B's later turn. Require a direct-path arrival estimate at B, clock plus
arrival uncertainty no larger than ±0.5 s, known bounds on each position,
and continuous signal coverage for the prefix. Keep ambiguous vocalizations,
unresolved competing sources, and tracks spanning gaps outside the primary
score. An archive with only clicks of uncertain type or source fails this check.
A first pilot can test feasibility only.

### Contrast

We use one fixed contrast to make the directional model falsifiable. Given
a social coda with ≥3 clicks reaching B in its first second, compare ≥5
clicks with 3–4 by one second. Count the onset. This is an opening-density
distinction. It does not depend on finding the end. The high-density rule
is a hypothesis, not a meaning. Use the first qualifying A in time for a
given B then skip starts within 30 s. Abstain on simultaneous callers.

At the estimated first arrival plus one second, take that instant as t and
use [the geometry in the plan](PLAN.md) for the actual A, with no nearest
neighbour substitution. Use times relative to t. Convert endpoints with
linear interpolation only within 1 s sampling gaps, using only samples
available by each endpoint. Require the side and separation classification
to survive clock endpoints, the nominal alignment and bounded track errors.
For a conservative circular error bound e on a displacement, sum the two
point-error radii. Require length minus e to exceed the gate and angular
distance from the side boundary to exceed the sum of asin(e/length)
for B's displacement and the line of sight. Bound range change by the sum
of all four position radii. If classifications conflict, abstain. Record a
failure to follow B as censored. Preserve every eligibility and exclusion
count by call type. Motion by t may already reflect a reaction.

Predict B's course change over the next ten seconds. Add 5° in the direction
of A only after the denser opening and only while range is growing by ≥5 m
per 10 s. Compare with the unmodified half-prior-turn model, straight ahead,
steering on separation regardless of sound, the same correction after either
opening irrespective of separation, and steering only after the other
opening on separation. Demand a gain also against a separately trained
ridge baseline with prior course changes, both speeds, distance and change,
relative angle sine/cosine, A's heading relative to B, and prior call counts
of each in 20 s. Use penalty 10, standardized columns as in the plan, leave
whole encounters and same/repeated dates together. Compare adding the fixed
rule to this same stronger baseline. Report changes separately on shared
opportunities and all eligible starts. Score shifted cue labels by circularly
moving the opening labels one eligible call forward within encounter,
the genuine side reversed, a wrong companion if available and earlier
windows ending at least 2 s before the sound. Check movement before any
plausible arrival. A general tendency to orient to any sound remains a rival.

Primary score is paired gain in squared wrapped angular error over the
stronger baseline, equal weight per encounter group. Positive average
gain ≥1 deg², a positive lower 95% encounter bootstrap bound (10,000
replicates, seed 610), positive in each direction and after dropping each
encounter, and superiority to all controls are necessary to retain the rule.
For inference require ≥10 independent encounter groups, ≥5 with both
opening classes on separating pairs, ≥10 dense separating opportunities
on each side. These are minimum feasibility requirements. Reassess power
using outcome-blind counts before any confirmatory collection. Use one
pair on a single night only for measurement. Report no biological result
if assignment, exposure, uncertainty or support is missing.

This protocol freezes a prediction. A full custodian study would still
need a documented source-specific time conversion, an outcome-blind
inventory and a genuinely separate test sample. No requests were sent.
