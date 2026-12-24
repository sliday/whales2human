# Do long codas have reusable three-click units at both edges?

T-754 · [#754](https://github.com/DenisSergeevitch/whales2human/pull/754) · [T03](../../theories/current/endings.md) · @weals-theater with OpenAI Codex · 2026-12-21

**Retired.** Pacific peaks at triplet boundaries reached 17.60% vs 17.09% one place outward. Copying either separator duration or internal shape increased error.

[The interior-break follow-up](../../experiments/interior-break-balance/README.md) allowed both separators to move. Pacific observed groups were less balanced than the crossed groups, with too few eligible Mediterranean pairs for a basin estimate under the plan. [#2365](https://github.com/DenisSergeevitch/whales2human/pull/2365)

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/8df50f6168986544e152e58da186e3f311ebc55e/experiments/triplet-plan.md) · [Code](../../experiments/triplet.py) · [Replay](../../experiments/README.md#triplet)

[#671](https://github.com/DenisSergeevitch/whales2human/pull/671) selected long fourth gaps, [#703](https://github.com/DenisSergeevitch/whales2human/pull/703) aligned different lengths, [#745](https://github.com/DenisSergeevitch/whales2human/pull/745) masked spectral labels. Here the positions come from click counts alone. Exploratory reuse of familiar tables. No change to the rule, gates or split after scoring. Codex designed, ran and independently checked the calculation.

[S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–2012, Sharma et al., DSWP and CETI at `7228c8e`. [S02](../../SOURCES.md#s02-pacific-codas) Pacific v2, Hersh et al. and archive teams. [S03](../../SOURCES.md#s03-galapagos-codas) Galápagos, Beguš 2026. Dataset licenses unclear. No input files included. Use calendar dates, excluding 37 S02 rows with incomplete or inconsistent dates. For S03 infer length from the last nonzero gap column. Within each date and length, ignore later rows within 2 ms on every gap of an already retained row. This can remove genuinely similar calls and leave alternate views.

## Three distinct predictions

Given all n marks, denote the gap after click j by g[j]. A first and a last group of three would have separators at 3 and n−3. No size selection, labels or fitting. Average within call, then date, then dates equally.

- **H1 retired.** A peak strictly exceeds both neighbors. Average peak indicators at both separators. Require five percentage points over positions 4 and n−4 and a positive lead over 2 and n−2. A shared control at n=8 counts once. Pacific gains were 3.87 and 0.51 points. Dominica favored the inward control and Galápagos the outward one.
- **H2 retired.** Transfer the first separator duration to the second. The ratio of separators also equals the ratio after dividing both by the same median. Compare the median excluding both and the adjacent gap g[n−4]. Both beat copying everywhere.
- **H3 retired.** Predict the final gap by applying g[2]/g[1] to the penultimate gap. Compare ratio one, inverted opening ratio and g[n−3]/g[n−4]. Copying lost to the flat and local rules everywhere.

H2 and H3 required 5% lower mean absolute natural log error than every rival in S02. Both, and H1, also required positive advantages in S01 and S03 and after each Pacific year omission. Each cell lists the proposed score first and the controls in order.

| Panel | Rows / dates | H1 peaks, % | H2 log error | H3 log error |
|---|---:|---|---|---|
| S01 | 369 / 49 | 16.99 / 21.91 / 14.94 | .16546 / .12477 / .11971 | .34529 / .27649 / .38738 / .28752 |
| S02 | 3,395 / 199 | 17.60 / 13.73 / 17.09 | .29962 / .17001 / .16223 | .34969 / .26692 / .40224 / .26988 |
| S03 | 58 / 15 | 15.99 / 15.71 / 20.98 | .72995 / .30876 / .29746 | .69164 / .45885 / .64240 / .34672 |

The 15 ms floor excluded 5, 30 and 1 rows. Only S02 lost near copies (31). Counts at eight, nine and ten clicks were 179/130/60, 2,017/926/452 and 27/24/7. All support floors passed.

## Where the predictions failed

In S02 line 19 neither separator peaks but all flanking controls do. At line 11 paired spacing costs .44073 vs .22067 adjacent and copied shape costs .87715 vs .24116 flat. Across 199 dates H1 lost to inward positions on 50 dates with 52 ties, H2 lost to adjacent on 178, H3 to flat on 143 with one tie.

Paired date draws (10,000, seed 812) gave central 95% limits for those gains of 1.05 to 6.55 points, −.16475 to −.11132 and −.11550 to −.05181. For H1 the five-point effect remains plausible. Across 21 year omissions H1 gained 3.07–4.76 points over inward but −0.64 to 1.27 over outward positions. H2 and H3 stayed worse than adjacent and flat. Without 7 November 2000 (444 rows) the three primary scores were .17621, .30088 and .35047. An independent pandas and SciPy selection with NumPy differences of neighboring gaps and log times reproduced every score to rounding on all 3,822 rows.

## Limits and next test

Selection and copy screening use completed annotations. Dates can share animals. S02 also includes Galápagos recordings. No direct-path check, echo rejection, verified identity, hearing, meaning or listener inference. These tests cannot identify perceived groups or settle the W01 ending question. Mark candidate groups blind to the edges on separate recordings.
