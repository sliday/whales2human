# Would losing an endpoint erase a mixed Galápagos spectral label?

2026-12-24 · @SeiOkami with OpenAI Codex · exploratory measurement audit

A coda can have one click whose automatic spectral code differs from all the others. Does deleting one endpoint mark turn these mixed sequences uniform more often than deleting one interior mark? I expect endpoint deletion to do so at least 10 percentage points more often. If discordant codes are exchangeable across click positions conditional on length and composition, the two deletion risks are equal. Endpoint concentration can reflect production, sound path, recording or annotation.

## Input and previous exposure

Use [S03 Galápagos](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš's [2026 OSF deposit](https://osf.io/xbaur/) of the 2023 catalogue, CSV SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`. The ledger identifies no separate dataset license. Keep source rows and case locators private. All 23 archive dates are reused in one exploratory panel, with no training, reservations or transfer. Before registration, a structure-only screen found 169 candidate singleton-minority rows across those dates with matching code and nonblank-gap counts. No minority positions or deletion outcomes were examined.

[#229](https://github.com/DenisSergeevitch/whales2human/pull/229) compares length mixtures by supplied whole-coda class. [#560](https://github.com/DenisSergeevitch/whales2human/pull/560) tests whether early mixed codes predict continuation, and [#679](https://github.com/DenisSergeevitch/whales2human/pull/679) forecasts a fifth-click code change. The [#2466](https://github.com/DenisSergeevitch/whales2human/pull/2466) spectral-stability versus pace question uses the same catalogue. This audit holds the sequence's original length and code counts fixed and varies deletion position without using pace or peak summaries.

## Eligibility and comparison

Require a valid ISO date in 2023, a nonnegative integer `codanum`, and a unique (date, codanum) among these date-and-ID-valid rows. Exclude all members of a duplicate key. Trim whitespace and lower-case the supplied code string. Require at least three `a/i` letters with no other characters and exactly n−1 finite positive decimal ICIs in the first n−1 of the 25 numbered fields, with all later ICIs blank. Count exclusions in that order. Audit `autovbycoda` on these rows as a separate check, comparing its stripped lower-case value to the common letter on unanimous strings and `?` on mixed strings. Report disagreement counts by original string status. Interpret the primary result as sensitivity of the reconstructed rule and attribute it to the archived field only if the audit agrees on all these rows.

The scored unit is one eligible row with precisely one minority letter. The clock is click index within the completed call. Enumerate deletions conceptually without joining ICIs or re-extracting acoustic features. Deleting an index leaves a uniform string exactly when that index carries the minority code. One comparison draws a mark uniformly from indices 1 and n. The rival draws uniformly from 2 through n−1. If the minority sits at an endpoint the two risks are (1/2, 0), otherwise (0, 1/(n−2)). Average the paired risks within each date, then give each date equal weight. The primary difference is endpoint minus interior risk. Report endpoints separately, weighting each first-only and last-only risk the same way, and repeat the difference within each minority-letter orientation. This table has no verified source identities, receiver or coverage clock. The test concerns deletion sensitivity of stored annotations.

## Uncertainty and decision

Require at least 100 scored codas and 15 dates. Report date counts, both risks, date differences and the range after omitting each scored date. Bootstrap 10,000 times with replacement over the sorted dates using Python `random.Random(8621)` and `randrange`. Use the 250th and 9750th sorted values as 95% limits. For a conditional reference, generate 9,999 trials with `random.Random(8622)`, drawing one minority index via `randrange(n)` per retained row, in date and codanum order. Give ties to the reference tail (difference ≥ observed within 1e−12), reporting (1 + tail)/10,000 without a separate decision gate.

Retain the material endpoint effect if gain is ≥.10, its lower bootstrap limit is >0, and every date omission stays >0. An upper limit <.10 rules out that material excess. Other cases are inconclusive. Repeat the difference keeping only the lowest codanum per same-date exact `(code string, positive decimal ICI vector)` as an influence check. Keep a private case list including all interior-singleton counterexamples. Verify counts and decisive risk differences independently through literal single-index deletion.

```sh
python -I -X utf8 experiments/galapagos-edge-labels/score.py --input /path/to/codasp.galapagos.20260423.csv
python -I -X utf8 experiments/galapagos-edge-labels/check.py --input /path/to/codasp.galapagos.20260423.csv
```
