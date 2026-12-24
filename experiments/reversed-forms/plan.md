# Does reversing a coda create a plausible different form more often than scrambling it?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

If catalogue forms occur in reversed pairs, reversing four clicks should reach another type more often than other permutations of the gaps.

[Four-click agreement](../../theories/current/type-flags.md) varied with confidence on these same visits. Test whether a **specific transformation** of the intervals leads to another recognized catalogue shape more often than generic reordering at the same duration. This is a structural check on accepted annotations, without audio playback, a recipient or a decoding claim.

Select all four-click rows with positive finite first three ICIs, nonempty codatype and loc and valid numeric year, month, day. Drop all copies of an exact three-gap vector repeated on one date in the same area. Use years as folds. For a test year pool both areas of every other year. For each type with at least ten such rows, compute the three componentwise median gaps (mean of the central two for even samples). Keep folds with at least two templates. Use all assignments regardless of model flags. The source model may already have seen all folds.

For each held call find its nearest template by sum of absolute differences in seconds, breaking ties by lexicographically smaller text label. Condition on correct recovery of the source label in original order and three pairwise distinct gaps. Compare reversed order 321 with the mean across 132, 213, 231 and 312. A transformation scores one if its nearest label is different **and** its template distance is no larger than the original distance to the original label, zero otherwise. Reuse the same templates and ties, with exact decimal arithmetic. Permutations preserve tempo and gap inventory. At the moment of comparison the complete call is known. This tests paired forms, not a recognition rule for an unseen receiver.

Average calls within date and dates equally. Require 100 eligible calls on at least ten dates. With support fail the five-point enrichment rule below 0.05 reversed minus comparison. A candidate must also have positive gain after removing each **test** date in turn with fitted templates fixed. Otherwise unresolved. Report years and dates and the number screened out at each step. No role or order information is used.

## Source, overlap and verification

[S782M](../../SOURCES.md#s782m-mediterranean-dialects) · Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), Balearic and Hellenic survey teams, OSF W39RM analysed codas, CC BY-SA 4.0. Use `S782M/med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Verify bytes before parsing. No source rows distributed.

Bind all areas and views sharing a date. The replay lists dates. No timing or identity link across files is assumed. The headers, first source examples and related studies were seen before this plan. The recordings are reused. No new outcomes for this comparison were calculated. This is one of six exploratory questions on overlapping catalogues. Any candidate remains descriptive.

Both commands use an external data directory `D`. Recount the central paired comparison independently. Print losses and date results and give the range on deleting one date, without treating correlated calls as independent trials.

```sh
python3 -I experiments/reversed-forms/run.py "$D/S782M/med.csv"
python3 -I experiments/reversed-forms/check.py "$D/S782M/med.csv"
```
