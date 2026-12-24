# The whale telegraph, local exploratory protocol, 23 December 2026

Question: can an entire stream be read as International Morse letters and
digits on one clock for three successive characters? Does real order
beat breaking the link between coda shape, neighbours and pauses?
Reference: ITU-R M.1677-1 (2009), sections 1 and 2. A–Z and 0–9 only.
The transcription rules, tolerance, coverage threshold and controls below
are our hypotheses, not ITU rules. No fitting a language or translating.

Prior exposure: recordings previously studied many times. A previous
feasibility tally counted alternating role labels and click-count changes
for a different, abandoned question. No Morse score inspected. T-1815 and
T-1885 concern code collisions and reversed coda forms. This test constrains
external spacing as well as within-coda ratios. One symbol per coda is a
deliberately strong assumption. No claim about who received what.

## Observations

S19A retagged.csv, SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856
is primary. S01 sperm-whale-dialogues.csv
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2
reuses most of the recordings, sensitivity only. One tag per date as in
the earlier gap-order audit. REC[2:6] in chronological order:
106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a.
S01 lacks 103a. Keep local roles separate by (REC, integer Whale).
No identity, attachment, source separation or hearing assumed.

Sort by numeric TsTo then input line. Round start, Duration and each
active ICI separately to microseconds (nearest, half up). Use original
rows as separators. A usable character has at least one click, all n-1
gaps present and positive, nonnegative duration, and absolute difference
between gap sum and duration at most 2 ms. Its pause to the next start
of that role is next TsTo minus current TsTo minus current Duration.
Require 0 < pause <= 10 s. No skipping malformed rows or bridging gaps.
The following row need only supply its start. Candidate runs are maximal
stretches of consecutive usable characters with measured pauses. Test
every consecutive triple in runs of at least three. Keep impossible
lengths as failures. Count overlapping windows descriptively. Also
report disjoint triples from run index 0,3,... and contributions by date.

## Two locked readings

1. Onset model. One click starts each dot or dash. Mark lengths are
   1 or 3 units. Each internal ICI spans a mark plus one unit of silence,
   thus 2 or 4. The pause from last onset to next first onset spans
   the final mark plus 3 (letter) or 7 (word), thus 4/6/8/10.
2. Gap model. An adaptation: successive clicks bound each mark, one
   ICI per dot or dash (1 or 3). The measured inter-coda pause is 3 or 7.
   No extra unit inside a character in this model.

For each triple allow any common positive dot length u. Each measured
interval, including each of three pauses, must lie within ±20% of its
target multiple of u, inclusive. Allow either boundary type anywhere.
Intersect the permissible u intervals over all legal spellings. Require
at least one dot and one dash in total. Count once even if ambiguous.
This best-case scan favours detection. A diagnostic drops the pause
constraint (onset reading leaves final mark unobserved, so no uniqueness
claim). Also report exact S,O,S letter triples, separate from a continuous
distress prosign. The occurrence of a spelling says nothing about intent.

## Decision and checks

An ordinary code for the stream should fit at least half the eligible
triples even with this flexibility. Require at least 100 triples across
six dates to decide. Additionally require higher coverage than shuffled
order, one-sided tail <= .025 per model (two tests). For each of 1,999
draws, independently shuffle whole coda gap vectors in each run, keeping
the original pause slots fixed. Same shuffled order for both models.
Runs in lexicographic (REC, numeric role) then chronological order,
random.Random(20261223), re-start each draw from original order. Use
(1 + draws at least as high)/2000. This null destroys local tempo trends
as well as coding. Its reference tail is not evidence of language. A
failure rejects only this operational criterion on this archive.
Repeat at ±10% and ±30% for descriptive sensitivity, no threshold search.
Do not promote a secondary check to a new claim.

Check wired examples of SOS and a broken clock. Check the two primary
totals independently. No raw rows distributed. No field intervention.
