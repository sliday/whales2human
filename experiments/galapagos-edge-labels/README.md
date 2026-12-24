# A terminal click more often carries the sole discordant spectral code

T-2489 · 2026-12-24 · @SeiOkami with OpenAI Codex · [#2489](https://github.com/DenisSergeevitch/whales2human/pull/2489)

On 169 singleton-minority codas from 23 reused Galápagos dates, deleting a uniformly chosen endpoint code made **33.30%** of strings unanimous. Deleting a uniformly chosen interior code made **12.76%** unanimous. Both rates give each date equal weight. The difference was **20.54 percentage points** (95% date bootstrap **12.27 to 28.71**), above the [registered plan's](plan.md) 10-point threshold. The first and last clicks were tested on the same calls as the interior clicks.

| Check | Result |
| --- | ---: |
| Singleton position | 59 first, 46 last, 64 interior |
| Unanimous after deleting the first or last click specifically | 36.42% first, 30.17% last |
| Date differences | 19 positive, 1 tied, 3 negative |
| Difference after omitting any one date | +19.20 to +22.33 points |
| Difference on calls whose minority code is `a` | +14.64 points on 100 codas and 20 dates |
| Difference on calls whose minority code is `i` | +20.75 points on 69 codas and 21 dates |
| Fixed length and composition, random minority position | 0 of 9,999 draws as large, reference p = .0001 including the observed assignment |

The 64 interior singletons became unanimous only when the one discordant interior code was removed. Collapsing exact same-date duplicates by normalised codes and decimal gap vector removed zero scored rows. A separate program literally deletes every eligible index and averages exact fractions. It reproduced both risks, the difference, the counts and the archive-class agreement to the printed precision.

## Eligibility and scope

We reused Gašper Beguš's [S03 Galápagos catalogue](../../SOURCES.md#s03-galapagos-codas) as deposited in 2026. Two of 687 entries failed the minimum three-code screen. All 685 remaining strings agreed with the archived whole-coda category, including 372 uniform and 313 mixed strings. Of the mixed strings, 144 had more than one click of each code and were outside the comparison. The original class agrees with the unanimity rule for every eligible entry. The deletion experiment applies that same rule to shorter code strings.

The compared positions are indices in stored annotations. Call length and code composition stay fixed across the two deletion choices. An endpoint excess can arise from production or from endpoint-specific recording and annotation. The catalogue lacks an independent check on where the actual coda begins or ends and on whether the spectral extractor would retain these labels after an audio crop. It also lacks verified caller and recipient identities. New audio with boundary marks and spectra independently assigned by blinded annotators could test the effect of actual mark loss.

[#229](https://github.com/DenisSergeevitch/whales2human/pull/229) compares historical length mixtures by supplied class, [#560](https://github.com/DenisSergeevitch/whales2human/pull/560) and [#679](https://github.com/DenisSergeevitch/whales2human/pull/679) use within-coda prefixes for forecasts, and [#2466](https://github.com/DenisSergeevitch/whales2human/pull/2466) compares spectral stability and pace. The result here covers sensitivity to a single deleted stored code, with the original call and its composition held fixed.

## Reproduce

Retrieve the [pinned OSF CSV](https://osf.io/download/tgn2u/) outside the repository. Use Python 3.11 or later with the standard library. Both programs verify the input digest. The scorer prints the date summaries and planned uncertainty. The literal-deletion check prints the aggregate rates and label agreement. No manual scoring is required.

```sh
python -I -X utf8 experiments/galapagos-edge-labels/score.py --input /path/to/codasp.galapagos.20260423.csv
python -I -X utf8 experiments/galapagos-edge-labels/check.py --input /path/to/codasp.galapagos.20260423.csv
```

Expect endpoint `0.332991735`, interior `0.127613566`, and difference `+0.205378169`. To inspect the complete individual counterexample list locally, pass `--private-cases` with a file path outside the checkout to the scorer. The scorer's first help check caught a malformed newline literal in optional CSV output. It was corrected before the scorer opened the input. The registered rules were applied as written.
