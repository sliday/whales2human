# Do coda types rank recordings by speed alike in Dominica?

@weals-theater with OpenAI Codex · 23 December 2026 · external catalogue check

[The Mediterranean comparison](https://github.com/DenisSergeevitch/whales2human/pull/1882) found 64.35% agreement across types and 59.17% across click counts. The rule here shares **no field encounters** with that test. A common tempo shift in a recording should order two recordings the same way for different forms. A change in type frequencies alone need not. A file clock, selection of a caller or the classifier itself could also align the ranks.

[The Dominica unit study](https://github.com/DenisSergeevitch/whales2human/pull/1122) compared units across dates. Here compare recordings within a unit on one date. [Catalogue continuity](../../theories/current/coda-815.md) shares historical observations but tests neighbors. Neither row order nor coda number is a clock. We estimate a property of completed annotations, after all calls in both recordings are available. No assignment of caller or recipient, onset forecast, causal ordering or listening behavior enters.

## External sample and overlap

Use [S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant, Gruber, Gero and Beguš (2026), Project CETI, with field collection and attribution by the Dominica Sperm Whale Project. Use [Results.xlsx](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx) at revision 3c0fe9dc49c08c315995ae92e4de9045e07f2b82. Verify SHA-256 eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29. No separate license identified. Distribute no workbook records.

The [source ledger](../../SOURCES.md#which-recordings-overlap), open PRs, LOG and [issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) were checked. The public S02 and S03 headers lack a recording field for this rule. The S82R workbook has recording, unit, type and interval fields together. Use all 83 historical Dominica dates represented by keys 1 through 4930 inclusive, calendar years 2005–2012. The scorer prints their inventory including dates without eligible pairs. No training or tuning. Unlike the Balearic and Hellenic visits, these Caribbean recordings share material with S01, S28V and other studies in this repository. Exclude all parallel tables and all later S82R rows. Previously inspected items include the parent scores, related catalogue studies, workbook structure, historical date and label dictionaries and the first example. No file tempo comparison on these rows was calculated before this plan. This is an exploratory transfer on existing data, with no claim of a newly reserved test set.

## Map the fields before scoring

Read all rows including hidden rows of allcodas. Use numeric codaNUM2018 for the key range only. Require a complete integral Excel Date (day zero 1899-12-30) in the period above and nonempty REC and Unit. Use the two exact text identifiers, with one area for all Dominica. Unit stands in for the Mediterranean repertoire field and REC for file. Require nClicks an integer 3 through 10 and the first nClicks−1 ICIs finite and positive. Ignore Duration and later cells. Interpret the stored XML decimal values in seconds. Because Excel encodes values such as 0.293 with binary tails, round each interval to the nearest 0.0000001 s, ties to even, before summing or comparing it, as in the precision screen of [#815](../../theories/current/coda-815.md). Exclude a gap that rounds to zero. Use the last whitespace token of ELKI2name as the type. Drop missing tokens and NOISE ignoring case. Retain numerical names, including 699, literally. Within this screened set remove **all** copies of every exact interval vector repeated anywhere on the same day, even across units or files.

## Apply the original decision unchanged

Follow [the original plan](https://github.com/DenisSergeevitch/whales2human/pull/1882/files). For each date and Unit take every unordered pair of distinct REC values. A form is (type, click count). Require at least two shared forms. Take the median summed gap span for each shared form in each recording, allowing one call and averaging the middle two values for even samples. Compare every unordered pair of shared forms. Give 1 if the same recording is shorter in both, 0 if the two rankings disagree, and 0.5 if either comparison ties. Randomizing the direction independently for each form at fixed magnitude gives expectation 0.50. The guard uses only pairs with different click counts. For each analysis separately average form comparisons per recording pair, eligible recording pairs per date across all units, then dates equally. Drop empty groups. Never treat a file reused in several pairs as independent.

Require ten eligible dates overall and five in the guard. With support, a main score below 55% or a guard score at or below 50% fails the proposed transfer. A candidate requires passing both thresholds and both scores staying strictly above 50% after every single-date omission. Otherwise unresolved. Display counts, exclusions, daily rates, counterexamples and the full ranges on deleting a date.

As diagnostics only, report pooled comparisons, single-unit omissions (recompute date means, omitting empty dates) and each of two separate reruns. First use the exact stored decimal gaps without rounding. Second exclude the token 699 before duplicate removal, since a numeric label could hide a rejection code. Neither changes the primary decision. These data have no continuous timing or independent checks on simultaneous recording views. A skeptical test would require independent type labels, calibrated clocks and repeated localized callers.

## Replay

Use Python 3.11 or newer from the repository root with an external input directory D. Rebuild the decisive counts and both estimates with a separate workbook parser and a different traversal.

```sh
python3 -I experiments/dominica-tempo/run.py "$D/S82R/Results.xlsx"
python3 -I experiments/dominica-tempo/check.py "$D/S82R/Results.xlsx"
```
