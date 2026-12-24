# Does the recording tempo result survive different weights on later dates?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

[The Mediterranean result](https://github.com/DenisSergeevitch/whales2human/pull/1882) and [historical Dominica result](https://github.com/DenisSergeevitch/whales2human/pull/1899) cleared the original thresholds with equal date weights. Pooling comparisons diluted the effect. A file-wide shift, if common across both sparse and dense dates, should survive giving more weight to days with more opportunities. Test this stronger claim on a separate set of dates. [#1122](../../theories/failed/coda-1122.md) ranked units and [#1198](../../theories/failed/coda-1198.md) used cross-date corrections. Neither estimates the effect of weighting same-day recording pairs.

## Test sample

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), fieldwork by the Dominica Sperm Whale Project. Use the retagged table at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93 in S19A/roles.csv, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. The data licence is unclear. Link only. Verify the bytes first.

Use all 14 deployment dates. Group by the year and day encoded by the following list. In 2014 use sw106a, sw114b, sw119a. In 2015 use sw061b, sw078a, sw085a, sw090a, sw091b, sw097a, sw100b. In 2016 use sw103a, sw115b, sw133b, sw134a. These have the most rows per date before filtering, with alphabetical tie-breaking. Keep only this tag each day, including the unidentified group sw103a. Do not combine views, catalogues or reannotations. Require an exact REC, Tag and Unit, nonempty guy_coda_type, 3 to 10 clicks and positive finite first nClicks−1 gaps. Round each gap in seconds to 10⁻⁷, ties to even, before screening positivity and summing. Remove **every** copy of a repeated complete gap vector within a selected tag. Group by date, tag and recorded unit. Compare different REC excerpts within the group. Use the exact supplied type and count together for a form. These are excerpts on one recorder. Distinct recording sessions, independent type assignment, caller identity and reception are not established.

None of these field dates entered the two parent tests. They have been studied extensively elsewhere, including [#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887). In particular the source catalogue is shared with the separate role-restriction analysis. The later S82R rows lack ELKI2name and cover these same encounters. Do not pool them with S19A. Catalogue headers, labels, counts by tag, other research and the parent outcomes were seen before this plan, but no new recording-rank outcomes. No training. The new type field and REC structure make this an exploratory transfer.

## Fixed test and diagnostics

Take every unordered pair of different recordings in the group. For every unordered pair of distinct shared forms, compare the median summed gap duration of each form in each recording (one occurrence suffices, average the middle two for even samples). Score 1 if the same recording is faster in both forms, 0 for opposite directions and ½ for a tie in either. A random independent direction for each form gives expectation 50%. Separately restrict to forms with different click counts. Never fill empty cells.

Four estimates use the same comparisons in each panel.

1. **Date** (parent rule). Average comparisons for each recording pair, then those pairs per calendar date, then dates equally.
2. **Recording**. For each recording inside its group average its eligible recording-pair means. Average these recording values equally across the sample.
3. **Pair**. Average the recording-pair means directly.
4. **Comparison**. Give each individual pair of forms on a pair of recordings equal weight.

Also show the effect of pooling comparisons **within** dates before averaging dates. Replace each within-recording median by the arithmetic mean and, separately, by a 20% trimmed mean (remove floor(n/5) values from each end). Keep eligibility unchanged. These diagnostics cannot change the verdict.

For the new sample report the original rule first. Require ten eligible dates overall and five in the different-count guard. A candidate needs ≥55% overall, >50% in the guard and >50% after every single-date deletion in each. An overall miss or guard ≤50% with sufficient support fails. Inadequate support or only a deletion failure is unresolved. The **stronger prediction** requires the same bounds under **all four** weightings with medians. Report both decisions. With fewer than the required dates no negative or positive decision. Prior samples are descriptive controls only.

For every weighting report the concentration of date weights via 1/sum(w²) after normalization. For the median estimates resample contributing dates as blocks 10,000 times with replacement (Python random.Random(1882), sorted dates, reset per panel, sample with randrange). Retain their original internal counts. Give the 250th and 9750th sorted estimates, deletion ranges and dates with the most leverage. These are sensitivity summaries, with no assumption that the same recordings or social groups supply independent trials. Compare dates having just one file pair against those having several. Drop 1 April 2015 and combine 7–10 April and 12–13 May into two respective date clusters in an extra diagnostic for nearby days. Recount the main and different-count comparisons independently.

## Reference samples

Keep the original screens and verify hashes. [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), Balearic and Hellenic teams, OSF W39RM, CC BY-SA 4.0. Use S782M/med.csv `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Match loc, calendar date and grpvar, group by file, use codatype and count. Use exact decimals, discard every copy of a repeated gap vector within area and date.

[S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant, Gruber, Gero and Beguš (2026), CETI and DSWP, revision 3c0fe9dc49c08c315995ae92e4de9045e07f2b82, no separate data licence identified. Use S82R/Results.xlsx `eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29`. Take allcodas historical keys 1–4930, valid integral Excel dates in 2005–12, Unit, REC, final ELKI2name token excluding absent and NOISE, including 699. Match Unit and date, use 10⁻⁷ s rounding and discard all copies of repeated gap vectors on that date. Both reference panels require the same 3–10 clicks, positive usable gaps and nonempty grouping fields. No source rows shared.

Run from the repository root with Python 3.11 or later and external data root D.

```sh
python3 -I experiments/tempo-weights/run.py "$D"
python3 -I experiments/tempo-weights/check.py "$D"
```
