# T-1662 follow-up: do unit annotations change the unseen-unit split?

2026-12-23 · @SeiOkami with OpenAI Codex · exploratory

For each coda used as a test case, ask which codas on other days each catalogue would exclude from training because it assigns them to the test coda's social unit. Predict that Vachon et al.'s `FVUnit` changes these exclusions more than their legacy `SGUnit` does, taking Sharma et al.'s `Unit` as the reference. A bijective relabeling gives the same exclusions. This audit measures split membership before any model fitting. No speaker identity, listener, response or time horizon is observable. Dates and recording identifiers identify annotation groups; catalogue order supplies no event clock.

## Cases and sources

Use the shared 2005–2016 sample of [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` and [S28V](../../SOURCES.md#s28v-caribbean-repertoires) `FULL`. [#1662](https://github.com/DenisSergeevitch/whales2human/pull/1662) found 7,455 gap matches across 69 shared dates at five or more clicks. [#2081](https://github.com/DenisSergeevitch/whales2human/pull/2081) examines match ambiguity, [#2318](https://github.com/DenisSergeevitch/whales2human/pull/2318) compares classification under alternate splits, and [#2076](https://github.com/DenisSergeevitch/whales2human/pull/2076) compares acoustic and label overlap. Here the coda keys and acoustic vectors are held fixed and the eligibility decision is the outcome. These recordings have served earlier studies, including #1459. Before freezing, we inspected headers, unit vocabularies and coverage counts, plus the published #358 example of an unknown legacy unit with a named FV unit. No joined unit outcomes were inspected. All cases are exploratory, with no reserved group.

Join positive integral `codaNUM2018` to `coda#`, counting uniqueness over the entire source tables before filtering. Trim whitespace. Require identical valid dates, years 2005–2016 inclusive, and identical integral click counts 5–10. Read S01 dates day first with slash or hyphen. Build workbook dates from Year, Month, Day. Require the first count minus one indexed gaps to be finite and positive and their maximum absolute paired difference at most 0.00101 s, by exact decimal arithmetic. Ignore later gap fields. Reject duplicate keys on either side, missing keys or unverified matches. Require nonempty trimmed FULL REC. Group dates sharing any literal nonempty REC in the 2005–2016 FULL rows by transitive closure.

Trim and uppercase unit labels. For the primary screen all three must match ASCII `[A-Z]+[0-9]*` and differ from `UNK` and `ZZZ`. Blank and composite labels abstain. Report each exclusion and coverage by field and date. A diagnostic admits hyphen- and slash-separated compound labels as literal categories, still excluding blank, UNK and ZZZ, without assigning component membership. A second diagnostic uses the primary label rule with a 0.00010 s gap tolerance. Neither changes the decision.

## Scoring and decision

Use unordered pairs across distinct dates in distinct recording groups. For a date pair keep the common support of coda pairs called same-unit by at least one of S01 Unit, SGUnit or FVUnit. Require at least 20 such pairs for that date pair. Each view's decision is equality of its labels for the two calls. Divide each S01 comparison's disagreements by the common denominator and report both directions. A disagreement in the S01-same direction would admit a call under the alternative that S01 would exclude. Average across date pairs with equal weight. Primary contrast is mean disagreement for S01 versus FVUnit minus S01 versus SGUnit.

Require at least ten participating dates and ten recording groups. Recompute after omitting every group and show the range and worst influence. With G participating groups, use 1.96 times the delete-group jackknife standard error, square root of (G−1)/G times the sum of squared deviations of leave-one estimates from their mean, for a descriptive 95% interval about the full contrast. A material increase requires the lower interval bound and every leave-one contrast to exceed 0.10. Rule out that magnitude on this sample when the upper bound is below 0.10. Otherwise report unresolved. Abstain if any deletion leaves no score or support fails. Report all discordant date pairs. Pair counts share calls and dates. The interval is descriptive because the same social units may appear across groups.

## Replay

S01 Sharma et al. 2024, Project CETI and Dominica Sperm Whale Project, revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`. Article CC BY 4.0, separate table terms unclear. S28V Vachon et al. 2022, figshare 19732274 v1, CC BY 4.0, `rsos211737_si_002.xlsx`, SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`. Keep source rows and joins private. Publish original methods and aggregate results.

Verify hashes before parsing. Count from label contingency tables. Independently enumerate coda pairs and compare date-pair denominators and directional counts. Test invariance to bijective renaming and both disagreement directions on synthetic labels.

```sh
python -I -X utf8 experiments/unit-split-annotations/run.py "$S01" "$S28V"
python -I -X utf8 experiments/unit-split-annotations/check.py "$S01" "$S28V"
```
