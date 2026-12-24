# Does the faster recording stay faster across coda types?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

A shared tempo change should make different coda types rank two files in the same order within a visit.

[Holding out a file](../../theories/current/file-split.md) showed composition differences on these same visits. Test a different consequence. If files differ by a common speed factor, two distinct types present in both should rank their files alike. A change confined to the mix of forms need not alter within-type tempo. There is no time order assumption.

After annotation, retain nclicks 3 through 10 with finite positive first nclicks−1 ICIs. Require nonempty loc, grpvar, file and codatype, and valid numeric year, month, day. Use all such dates as one retrospective cohort. Drop all copies of an exact ICI vector repeated that date in that area. Treat text codes exactly as printed, grouping files inside the same loc, date and grpvar. For each unordered pair of distinct files from this group, take the shared (codatype, nclicks) labels. Compare every unordered pair of distinct shared labels. A single call suffices per file and label. Compute median span per label per file using the sum of the ICIs of each call and averaging the middle pair for even samples. Use decimal intervals.

Give one for the same direction of median difference in the two types, zero for opposite directions and half if either ties. Randomizing which file is faster independently for each label conditional on the magnitude gives 0.50. As a guard against adjacent types of the same length being misclassified into each other, repeat using only type pairs of **different click counts**. Average scores over label pairs per file pair, over eligible file pairs per calendar date, then equally over dates in each analysis. Files can enter multiple comparisons. Report group, date and opportunity counts.

Require ten dates in the main test and five in the guard. With support fail the common-speed prediction below 55% main or at most 50% in the guard. A candidate also requires both means above 50% after every single-date omission. Otherwise unresolved. File clocks, repeated callers and selection of which forms are recognized remain possible explanations.

## Source, overlap and verification

[S782M](../../SOURCES.md#s782m-mediterranean-dialects) · Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), Balearic and Hellenic survey teams, OSF W39RM analysed codas, CC BY-SA 4.0. Use `S782M/med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Verify bytes before parsing. No source rows distributed.

Bind all areas and views sharing a date. The replay lists dates. No timing or identity link across files is assumed. The headers, first source examples and related studies were seen before this plan. The recordings are reused. No new outcomes for this comparison were calculated. This is one of six exploratory questions on overlapping catalogues. Any candidate remains descriptive.

Both commands use an external data directory `D`. Recount the central paired comparison independently. Print losses and date results and give the range on deleting one date, without treating correlated calls as independent trials.

```sh
python3 -I experiments/file-tempo/run.py "$D/S782M/med.csv"
python3 -I experiments/file-tempo/check.py "$D/S782M/med.csv"
```
