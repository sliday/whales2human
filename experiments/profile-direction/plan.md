# Can we tell which of two profiles a change points toward?

23 December 2026. @ormeilu with OpenAI Codex. Local exploratory follow-up.
[Contact calls](../../theories/current/contact-calls.md) classified single
5R1s with references from other days including the future. [T-486](../../theories/current/borrowed-rhythm.md)
screened resemblance to another voice and reported unstable individual cases.
We reuse the same historical Dominica catalogue, including 11 February 2010.
Both results, the disputed clip joins and the [Mauritius comparison](../../theories/failed/unfamiliar.md)
are known. Before calculating new scores we ask a different question.
Can yesterday's **difference** between voices order two sounds today, and
would the implied choice for a third voice survive a missing reference date?

## Frozen inputs and split

Use only Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues),
DominicaCodas.csv at 7228c8eed2cc27ddd23b74c51aeccec9d762389e.
Require SHA-256 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45.
Use all first 4930 data rows, 2005–12, and no later records. Follow
[known](../contact_signals.py) for nonempty Unit, four decimal digit IDN,
five clicks and four positive gaps rounded to integer ns (float seconds
times 10^9, nearest even). Exclude a date and exact gap tuple attributed to
multiple qualifying IDs before selecting CodaType 5R1. Within unit, date and
ID keep one per identical tuple (lowest codaNUM2018). Use DD/MM/YYYY dates.
Do not infer sequence, co-presence, tag attachment or arrival from row order,
file, date or waveform joins. No audio or other annotation. All groups reused.

Freeze profiles at the start of each recorded day using all strictly earlier
days within unit. Require at least three eligible examples per reference ID.
Each example is the vector of natural logs of the four fractions of total gap
duration. Profile = call mean of these vectors. B and C in ascending numeric
ID order. No fitting on outcome dates. A scored date may enter later histories.

## Calibration with known labels

For every unit-day and unordered pair B,C both credited with at least one
eligible coda that day, ask if the earlier profile contrast D = B minus C
orders **one coda of each** correctly. After both are complete, score all
cross-products. Given the B call x and C call y, award 1 if (x−y)·D > 0,
0 if negative, half for ties (absolute score at most 1e-12 throughout).
Equivalent to lower total squared distance under correct versus swapped assignment.
A common additive recording shift cancels. Repeat with log total duration in
seconds alone and with the historical labels swapped. Equal weight per call
pair within ID pair, then per ID pair within calendar day across units, then
per day. Show every day, denominators, and range after dropping each evaluation
day and separately each ID from all pairs involving it. No independent-trial
intervals. Report all single-date training deletions separately per pair,
rebuilding both profiles, abstaining below three. Missing references are
coverage losses, never successful decisions.

Use 75% (three correct to one wrong) as a practical calibration target and
require a strict win over duration and chance (.5), including every evaluable
day and ID omission aggregate. A miss retires this criterion on this archive.
Even a pass is inconclusive for generalization with fewer than five scored
dates or fewer than two units, or if an omission leaves no comparisons.
Repeated individuals and acoustic attribution remain rivals.

## Stress test with a third voice

For each calibrated pair-day take every other same-unit ID A with at least
two distinct eligible calls that day. No prior A profile needed. Treat every
unordered pair of A's calls as a possible contrast x−y, lower catalogue number
first purely for reproducibility. The sign of (x−y)·D says which candidate gains
in relative squared-distance advantage. Reversing the contrast reverses both
votes. **Disagreement** is therefore observable even with no chronology.
Compare the full vote to omitting each earlier calendar day contributing to
either B or C, from both profiles together. Report counts for all day deletions,
any lost support, ties, any strict reversal and a concrete reversal if present.
These flags may overlap. Call a contrast robust only if every deletion is
supported and yields the same nonzero vote. Report fractions per A,B,C day
and their equal-day mean (equal triples within day). A single strict flip
falsifies invariance to one missing day. No eligible triples means unknown.
These contrasts are a sensitivity census, never independent turns or a test of
a listener. An independent calculation will check the pivotal counts.

If stable, test a real source A's consecutive same-form change at the last
click against which of B and C starts moving toward A within five seconds,
on new synchronized recordings, with prior motion and range in both models.
If unstable, require reproducible reference directions before looking at
movement. No progress change from this audit.
