# T02 · Does the sound of the opening select an older ending?

2026-12-23 · @Nafarion with OpenAI Codex. Exploratory. #1841 found
that preserving role slots can account for apparent fourth-call returns.
Try a different measurement on the same recordings. In four successive
marked trains A B C D, where A and C end differently, will D end like
whichever of A or C its first click sounds more like? Compare to copying
C every time. B stays in place. Also isolate A B B prefixes where
return competes with a run. Other possible explanations include level,
recorder geometry, overlapping trains, persistent background, a repeated
source and manual grouping. Neither sender nor recipient is known.
Nobody's response, perception or intent is implied.

[Earlier worksheets](../fourth-return/plan.md) and outcomes including
rhythm classes already seen. [#803](../../theories/current/spectral-rank.md)
compared fine structure *inside* one train. Use broad bands inspired by
[#579](../quiet_spectral.py) across trains. Its two audio-only annotation
sets regenerated before this plan, counts known, acoustic choice scores
unseen. No tuning or reserved animals.

## Windows

Use exactly the 19 S04 and 33 Remote sound/worksheet pairs in
[the manifest](../remote-shortage-files.tsv), SHA256 in
[May](../missed-codas/inputs.sha256) and [Remote](../paired-opening.sha256).
Omit disputed sw140b_Coda_27 and sw143a_Coda_8 entirely (#152).
Treat sw140a and b as views on May 20 2018, sw143a May 23.
Report b alone for May 20 as a sensitivity. Separate the 13 known-date
Remote files ([date audit](../remote-shortage-checks.md#L854), CETI22-027
July 9 2022, CETI23 numbers 70 86 104 109 116 157 184 192 205 221 225
232 on March 1 2 3 4 4 7 10 10 13 13 13 15 2023 respectively) from the
20 unresolved files. Never treat files as independent days.

First worksheet per file. May from row 2 sorted nonblank times E onward,
column A must match size, B 1 wearer 0 pooled other for diagnostics.
Remote from row 1 all nonblank values in row order, omit rows with fewer
than two times. Skip empty rows. Sort trains by first click then sheet row.
Take every consecutive quartet within file with adjacent starts strictly
increasing by at most 10 s each. Require A B C each 3–41 clicks with
positive gaps, last mark at least 100 ms before D starts to reduce overlap.
Use marks as supplied, even when histories overlap each other. A's and C's
classes must differ. Class from last gap over mean of all earlier gaps
(decimal times, ratio rounded to nine places, half-even) below .8, above
1.25 or between inclusive (#1841). Predict D's class at 3 ms past the
rounded first mark. D size and later clicks only for scoring, missing
outcome if invalid by same size/gap rules or any later D click within
the prediction window. Offline segmentation and supplied completed
histories make this conditional. No real-time detection claim.

## Locked rule

Take channel one, native rate 60 or 96 kHz. Round first mark to nearest
sample (half up). Take 4 ms starting 1 ms before that sample, subtract
mean, symmetric Hann, Fourier transform without padding. Sum squared
magnitudes in 21 left-closed 1 kHz bands 3–24 kHz, take square roots and
normalize to unit length. Select A if its cosine with D strictly exceeds
C's by >1e-12, else C. Abstain if A C or D has no complete window or
zero norm. Accuracy including third-class misses. Report paired gains
over C, also A, B, majority of A B C (latest on ties), nearer log RMS
(raw 4 ms, floor 1e-15, ties C), and identical spectral rule shifted
20 ms earlier on common support. In May where A and C roles differ,
measure role selection and compare copying D's role. This is an oracle
diagnostic. The other role can contain many animals.

Before scoring report eligible histories, choices differing from C and
the subset greedily retaining disjoint row spans among disagreements
(earliest first per file). Even assuming every such choice resolves to
A or C independently, compute exact one-sided .05 binomial power at
65% A wins and minimum n reaching .8. Require at least that many
disjoint disagreements per dated panel and five dates with five each
for a strong test. Fewer means exploratory measurement only regardless
of sign. Within each panel pool windows and show each day and deletion.
Seek positive gains over C and controls on both dated panels, every
date deletion and >975 of 999 random rotations of D spectra (uniform
offset including zero within each file's scorable windows in time order,
NumPy default_rng(1841) per panel in sorted file order, fresh offsets
by draw). A diagnostic for local alignment, no exchangeability guarantee.

Stress tests separately require all four marked spans strictly disjoint,
remove adjacent pairs of same length whose corresponding gaps agree
within 2 ms (split at pair, #1058), and try both [A](../quiet_detect.py)
and [B](../quiet_spectral.py) S62R detectors from #579 in place of XLS,
using their times columns in place of rows. Detectors use later samples
and are retrospective reannotations only. Independently rebuild principal
decisions. No raw files committed.

### 2026-12-23 · Resolution before accuracy

[Support code](run.py) gives n=69 as the first possible 80% crossing
(discrete sawtooth, not a guarantee for every larger n). In May only
32 choices differ in 66 attempts, 21 row-disjoint, 11 and 10 by date.
In dated Remote 29/52, only 17 disjoint, 3,5,1,8 on four dates.
Idealized powers .357 and .235. Undated 118/230 with 74 disjoint cannot
rescue the split. No abstentions or missing targets in these panels.
Both dated panels fail the floor. Proceed as measurement only.

Use natural log of floored RMS and earlier shifted spectra for all
three marks together. Count A wins, C wins and third classes separately
on changes. Rotate with positive roll, one draw per file with cases.
Add a collision check for #636 and #1470. Drop a quartet if any OTHER
row's marked click lies within 5 ms inclusive of A, C or D opening.
This uses later labels for sensitivity only.

### After accuracy · 2026-12-23

May level copying scored 41/66 against 32 spectrum and 30 recency.
The same rule lost to spectrum on Remote. Check mechanism, no new
success criterion. On the 30 May different-role contests count how
often level selects D's marked role, how often it would select A
every time by chance given the observed choices and role frequencies
within each file (expected correct under uniform permutation of
selection), and compare that to spectrum. Repeat for same-role contests
where possible. Give every tag and deletion. If the apparent level
gain comes from tag position it should favor the correct role yet
need not help between like roles. Level comparisons also at −20 ms.
Report what happens to both controls when the loudest squared sample
in the on-mark segment is less than four times that in the earlier
segment for any of A C D (drop that row). Retain all in primary.
Class B beat C in all three worksheet panels. This comparison conditions
on A differing from C and deserves a separate selection audit.

### After level split · 2026-12-23

Following the 26/30 role match, rotate the whole D waveform feature
bundle within each file's mixed-role contests, as in the primary
rotation but restricted to these contests. Measure both level's
selection of the labelled role and its extra correct endings over
always choosing A (20/30), a strong alternative discovered here.
Report whether a choice ever changes the outcome against A when
the role matches. Check both dates separately, 999 draws per set.
