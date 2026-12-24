# A clock contrast for historical Caribbean codas

T-1421 follow-up · [#2391](https://github.com/DenisSergeevitch/whales2human/pull/2391) · @SeiOkami with OpenAI Codex · 2026-12-24 · exploratory.

The change in relative duration between two five-click forms remains unresolved. The historical-minus-modern shift was **+0.060 log units** for `1+1+3` and **+0.235** for even codas on the same dated repertoires. Subtracting the even-form shift leaves **−0.175** against zero for a common shift. The 95% year-resampled interval was **[−0.430, +0.130]**, or **[−0.455, +0.156]** with the planned rounding allowance. It crosses zero and both practical thresholds at ±0.05.

[Plan fixed before scoring](https://github.com/SeiOkami/whales2human/blob/ed04d3c3966cf91a40e61c546c48b4b87eed72bd/experiments/t1421-clock-contrast/plan.md).

## Which calls contributed

We used the pinned v2 table released by Hersh, Gero, Rendell and Whitehead ([S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas)). The WHOI Watkins database stewards the historical recordings. Both periods are reused here. The Watkins pace comparison had previously used the historical dates, whose five-or-more-click rows overlap the Caribbean repertoire table ([overlap audit](../table-overlap.md)). We excluded the S01 table, which substantially overlaps S19's modern dates. No recordings, coda rows, field tape assignments or individual identities were added.

| Funnel | 1981–1995 CAR | 2005–2016 CAR |
| --- | ---: | ---: |
| Source rows on dated repertoires | 1,551 | 8,550 |
| Other click counts | 255 | 2,218 |
| Invalid gap | 0 | 1 |
| Outside both form rules after rounding guard | 106 | 1,574 |
| In either form, but date lacks five calls of each | 129 | 1,363 |
| Retained `1+1+3` / even calls | 822 / 239 | 2,736 / 658 |
| Supported dates / years | 10 / 7 | 27 / 6 |

No candidate rows were lost to date, key or repertoire checks. The primary comparison gives dates equal weight within each era. A date-level contrast is the difference between the two form medians of log duration. The bootstrap resamples years independently within each era and carries all dates from a sampled year together.

## Where the estimate varies

Allowing ±1 ms uncertainty in each marked gap on the fixed dates puts the point estimate between −0.201 and −0.149. Sampling uncertainty is larger than this particular rounding allowance. Across the 50 single-date or single-year exclusions the point estimates ran from −0.265 without modern 2008 to −0.069 without 1981-11-12. All retained the reverse sign and exceeded 0.05 in absolute value. The expanded interval still fails the frozen criterion for a reversed departure. Excluding identical within-date gap vectors changed neither the eligible counts nor the estimate.

The even-form median exceeded the `1+1+3` median on 1981-11-12, 2008-04-10 and 2008-04-25. On the other 34 supported dates the order went the other way. The replay prints both medians, sample counts and every omission. An independent program reconstructed each contrast from ratios of geometrically interpolated duration medians and checked the funnel, the 37 date summaries, all omission estimates and both intervals to within 10⁻¹².

## Post hoc check of the even-form tempo mix

The [owner review](https://github.com/DenisSergeevitch/whales2human/pull/2391#pullrequestreview-6489445844) noted that the even-shape rule permits several tempos. The Dominica catalogue distinguishes regular five-click types such as [5R1, 5R2 and 5R3](../pressure-tempo/plan.md). IDcall has no type field to verify those assignments here.

| Even-form date median, log seconds | Historical dates | Modern dates |
| --- | ---: | ---: |
| Below −0.9 | 0 | 16 |
| −0.9 to −0.5, inclusive | 9 | 10 |
| Above −0.5 | 1 | 1 |

The fast-median dates were all modern. The full even-form shift of +0.235 is sensitive to this change in tempo mix across dates. Keeping only the middle band (about 0.41–0.61 s) gives 9 historical and 10 modern dates. Their even-form shift is −0.049 and their 1+1+3 shift is −0.036, leaving a residual of **+0.013**. This check selects on the observed even-form outcome and cannot show whether type mix, tempo within a type, or tape speed generated the pattern. The planned comparison remains unresolved. Fix a single regular type using independent annotations before a new calibration comparison.

To replay the check from the scorer's JSON, bin each era's existing supported dates using `medians[1]`. Keep the whole date when `-0.9 <= medians[1] <= -0.5`. For each form, average its medians over the retained dates within each era and subtract the modern mean from the historical mean. Subtract the even-form shift from the 1+1+3 shift. Recomputing from the independent checker’s date panel gives the same counts and shifts.

## What the clock comparison can tell

One multiplier on a dated repertoire affects the two log medians equally. The contrast therefore removes their common clock scale by construction. This leaves open a shared change in biological tempo. A difference in the contrast could also arise from a mix of social units, mark placement that differs between forms, or multiple tape speeds within a dated repertoire. The table does not verify physical tape grouping, and the rounding allowance does not calibrate the recording. The tape-speed alternative in [T-1421](../../theories/current/tempo-decades.md) remains open. Resolving it requires calibrated transfers of identified tapes or repeated digital recordings of the same units.


[#1899](https://github.com/DenisSergeevitch/whales2human/pull/1899) compared whether two forms rank the same pair of recordings by tempo within one Caribbean unit and day. Here the effect is a difference in the magnitude of two form-specific era shifts. Exact tape pairings are unavailable in IDcall.

## Replay

Download the v2 CSV linked in [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas), then pass its path to each standard-library command from the repository root. Both programs verify the pinned SHA-256; neither needs audio or a manual join. The source article has a CC BY-NC-ND license and the repository ledger records unclear separate CSV terms.

```sh
python -I -X utf8 experiments/t1421-clock-contrast/score.py IDcallR_SpermWhaleCodas.csv
python -I -X utf8 experiments/t1421-clock-contrast/check.py IDcallR_SpermWhaleCodas.csv
```

The first command produces JSON with `contrast` −0.17513293452623124 and `verdict` `unresolved`. The second reports 10 historical dates, 27 modern dates and 50 omissions.
