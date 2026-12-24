# Check an archive without using the turn

This local aid implements the minimum **counts** in [FIELD.md](FIELD.md).
I wrote it after scoring the earlier rehearsals. It has only been tested on
invented data. It takes no future positions, headings, echoes or outcomes.
Do not send private files to the repository. Use prepared records only with
permission. Summaries of rare groups may also be sensitive.

An analyst independent of the outcome must prepare the coarse input and
document which encounters share dates or animals, how the clocks, direct path,
interpolation and uncertainty bounds were obtained and how source and type
were decided. No guessing a speaker from proximity. No use of post-decision
samples to interpolate history. Do not use this tool to certify those steps.

Run `python3 -IB screen.py PRIVATE_JSON` locally. The file is a JSON list
with exactly the following fields on each candidate. This example is
synthetic. It has one usable left-side opening and insufficient support.

~~~json
[{
  "group": "day1", "receiver": "b", "source": "a", "t": 60,
  "attributed": true, "social": true, "uncontested": true,
  "aligned": true, "covered": true, "followed": true,
  "uncertainty": 0.5, "radius": 1, "clicks": 5,
  "points": [
    [[-20,0],[-10,0],[0,0],[-10,90],[0,100]],
    [[-20,0],[-10,0],[0,0],[-10,90],[0,100]],
    [[-20,0],[-10,0],[0,0],[-10,90],[0,100]]
  ]
}]
~~~

- Use a common elapsed clock in seconds in each group. Use opaque IDs.
  Combine non-independent encounters including the same date under one group.
  A missing source is null. The time t is estimated first arrival plus 1 s.
  Count clicks reaching B by t, including the onset. If timing makes the
  opening class ambiguous mark aligned false. Mark all simultaneous or
  unresolved competitors uncontested false, including near ties within
  clock uncertainty. Exact ties on receiver, group and time are dropped.
- The five flags require separately verified caller and receiver identity,
  a social coda, no competing source, calibrated time and tracks, and
  uninterrupted acoustic prefix and historical coverage under FIELD.md.
  False means abstain. The ledger records the first failing flag by name.
  A null uncertainty or value above 0.5 s abstains. Radius is a common
  upper bound in metres per position across all points and alignments.
  Never replace an unknown bound with zero. Use null for an unknown radius
  or missing points. All non-null quantities must be finite.
- Each of three arrays corresponds to early, nominal and late alignment.
  Compute them externally at t minus uncertainty, t and t plus uncertainty,
  following the gap and no-lookahead rules. Each contains B at −20, −10,
  0 s and A at −10, 0 s, relative to that alignment. Use local Cartesian
  metres with right-handed axes. No latitude or longitude. The same
  [geometry](tracks.py) runs on all three. The implementation includes
  equality at the 5 m displacement, 50 m distance and minimum side-angle
  thresholds in PLAN.md. The range change must stay entirely below 5 m or
  entirely at or above it. Endpoints are a sensitivity check. They cannot
  guarantee invariance between alignments. Mark aligned false for known
  intermediate changes.
- Reserve the first qualifying time per receiver and skip the next 30 s
  (exactly 30 qualifies). Only then use followed, the presence of valid
  follow-up tracking through t+10. Mark false for missing follow-up,
  regardless of why. Never provide the movement itself. Keep the starts
  without follow-up as censored. Compare follow-up loss by opening class.
- Counts split 3–4 clicks from ≥5 and show shorter openings separately.
  The flag minimum_counts_only requires at least ten groups with usable
  coverage, five groups with both classes while separating, and ten denser
  separating cases per side. This says nothing about detection power,
  independent group assignment, control availability or which forecast wins.
  A full study still needs independent clock and source checks, a frozen
  implementation of the stronger comparisons in FIELD.md and new encounters.
