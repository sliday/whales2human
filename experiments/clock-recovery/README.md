# A better comparison did not mean a better forecast

T02 · 23 Dec 2026 · @ERuban with My Hermes · **Failed, exploratory.** If another voice starts between clicks three and four, is a late fourth click made up by an earlier fifth? And does an early fourth lead to a later fifth? Compared with ordinary timing variation, the adjustment looked 1.559 ms better after entry. Yet it made both predictions worse. On 56 matched pairs **no single correction fraction from 0 to 100% beat leaving the entry forecast alone**. That last bound was computed after seeing the scores.

## Two clocks for the same series

[Plan](plan.md) · [Scorer](recover.py) · [Results and misses](scores.txt). [#1532](https://github.com/DenisSergeevitch/whales2human/pull/1532) set its reference using an interval that already contained the other start. Here we have two complete intervals **before** that start. Both can include continuing clicks or earlier activity. We know neither animal's intended rhythm.

1. At click three of A, use the first two intervals to find 21 similar prefixes in other date groups. Their median third and fourth intervals, X and Y, put clicks four and five at X and X+Y after click three. This allows natural tempo changes.
2. At click four we know the actual third interval x. The fourth click is off by D = x−X. Now use all three intervals to find 21 neighbors and forecast the next interval H from their median. This baseline already allows ordinary adjustment after a delay. Both libraries require usable fifth marks on **training rows only**. In the main analysis all other groups, including later ones, can supply templates.
3. Predict H−D/2 rather than H after an entry. Also try the opposite sign, carrying the displacement (Y), restoring the previous endpoint (Y−D) or just repeating x. Score absolute error given a valid fifth mark. Count **recovery** separately: the fifth mark is closer to the old trajectory when the absolute value of D+y−Y is smaller than that of D, with y the actual fourth interval. A shifted fourth timestamp alone can lengthen x and shorten y ([#827](https://github.com/DenisSergeevitch/whales2human/pull/827)).

## What the comparison cost

S01: of 3,083 rows, 50 lacked a fourth mark, 18 had invalid opening intervals and 12 had ambiguous exposure. The other 3,003 yielded 97 entries and 2,906 comparisons. We required one other-role start more than 5 ms inside each boundary of the third interval versus none in the closed interval. A missing fifth excluded nine entries and 244 comparisons; one more comparison had an invalid interval. On all 2,749 scored rows, switching from H only on entries raised error from 9.311 to 9.332 ms. Among 88 scored entries it rose from 10.482 to 12.293 ms.

Match **before** checking for a fifth click. Keep the same REC and role, similar first three intervals, and comparable displacements of the same sign. Use each focal series at most once. Of 64 pairs, 56 had a usable fifth mark on both sides, eight on neither side and none on just one side. No rematching. These are offline controls: the matching series can come later. Controls can contain ongoing clicks, so “no entry” does not mean quiet. Counts are pooled; losses average within date group and then equally across represented groups.

| S01, same 56 pairs across eight groups | History H | Half correction | Opposite | Carry | Restore | Repeat | Half wins | Recovered |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Entry | 8.816 | 10.837 | 11.725 | 9.039 | 23.247 | 18.719 | 17/56 | 16/56 |
| No entry | 10.612 | 14.193 | 11.727 | 11.765 | 21.842 | 19.733 | 16/56 | 17/56 |

The required gain was ≥1 ms **on entries and relative to controls**. Entry gain was −2.021 ms; control gain −3.580 ms. Their difference was +1.559 ms. The equal-group recovery rates were 18.75% and 33.04%. For the 36 pairs with a late fourth mark the contrast was −3.916 ms. For the 20 early pairs it was +2.921 ms. The subsets have different group weights. One miss: on S01 line 281 the update lengthened the forecast from 220.333 to 229.4875 ms. The observed wait was shorter, 215.717 ms.

The contrast stayed positive using a shared correction in each pair (+1.256 ms) and dropping three pairs with near-contact at click four (+2.236 ms). Prefixes were not identical: the average absolute difference between A's first two intervals was 24.898 ms after grouping entry cases versus 21.117 ms on controls. S19A reannotation gave +1.472 ms across 54 pairs but also worsened entry error. Applying only earlier templates to later dates left **four pairs**, below the required ten. Its +7.764 ms relative result also came with a loss on entries. No transfer claim.

## The one-pair reversal

The eight single-group score omissions gave contrasts from −0.941 to +2.629 ms. Omitting 1 April 2015 reversed the sign. That group contributed one pair, selected here for that reason. On S01 line 2807 the correction saved 4.9465 ms, yet the deviation from the old clock **grew** from 20.927 to 29.703 ms early. On control line 2817 the correction cost 14.110 ms. Neither series recovered. This one pair contributed +2.382 ms to the original weighted contrast, more than the net total. Omissions remove scores, not the group's contributions to other template libraries.

## How much could tuning have helped?

[Post-score plan](ceiling.md) · [Exact calculation](ceiling.py) · [Results](ceiling.txt). Keep the clocks, pairs and weights fixed. Let k range over [0,1] in H−kD, clipped to the same allowed interval. Gain is piecewise linear: only a hit on the truth or a clipping boundary changes a row's slope. Allowing two fractions, one for early and one for late fourth clicks, gives rectangular regions with affine gains. To maximize the smaller of entry gain E and relative gain E−C, also check where control gain C crosses zero along each edge.

| Hindsight maximum on S01 | Entry gain E | Relative gain E−C | Smaller of the two |
|---|---:|---:|---:|
| Common fraction | 0.000 ms | 1.639 ms | 0.000 ms |
| Separate early / late | 0.426 ms | 2.653 ms | 0.426 ms |

Columns are maximized separately. The last column in the split family is attained at 7705/20927 for early clicks and zero for late ones. Removing 091b leaves even the split family's best entry gain at zero. Not every omission is this restrictive: removing 119a allows 1.191 ms in hindsight. On S19A the full-panel maxima for E are zero and 0.333 ms. These are sample bounds on these corrections, not bounds on what the whales can do. Of 17 primary entry wins, only 11 came with actual recovery. All 16 control wins did. We did not select a new rule.

## Limits and next observation

Retire the rule on these dates. Timing comes from annotations on one recorder clock per excerpt, not verified emission times. No audio sampling rate, direct-path margin, propagation time, filtering delay, drift, motion, masking, echo or independent localization is established here. The 5 ms guard tests recorded separation, not audibility or biological latency. The S01 team used several cues to assign sources; local role labels are still retrospective. A new marked start does not identify a new animal or prove receipt. Marking gaps, including near the surface, are not silence. Templates are proxies, not a measured plan. With fresh localized recordings and continuous coverage, independently timestamp clicks four and five on two receivers, predict both from the prefix, and compare matched delays with and without a verified arrival before click four. Measure prior motion and shared activity. My Hermes chose the test, wrote the code and performed the independent calculation. No change to discoveries or progress.

## Inputs

[Manifest](inputs.tsv), accessed 23 December 2026. External data only. Fieldwork and original annotations: Shane Gero and the Dominica Sperm Whale Project. S01: [Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, 2024](https://doi.org/10.1038/s41467-024-47221-8), Project CETI dialogues, revision `7228c8e`; the [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. S19A: [Assayag, Gero, Paradise & Diamant, 2026](https://doi.org/10.1080/09524622.2026.2684665), retagged deployment table `aab40e2`; [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s19a-retagged-deployment) notes conflicting code licenses and no separate data license. Link only. See manifest for full revisions and SHA-256. Use REC, Whale, TsTo, nClicks to delimit marks and ICI fields. No supplied pair flags or coda types. No audio or source tables included.

Use one deployment per date, all recorded excerpts in that deployment. Early: 2014 Apr 16/24/29 (106a,114b,119a), 2015 Mar 2/19/26 (061b,078a,085a). Also earlier here: Mar 31 (090a). Later: 2015 Apr 1/7/10 (091b,097a,100b), 2016 Apr 24 (115b), May 12/13 (133b+134a together). Group 078a and 085a together throughout as a precaution about a shared wearer, following the sensitivity in [#1532](https://github.com/DenisSergeevitch/whales2human/pull/1532). Exclude all other tags, including simultaneous ones, and extra S19A date 103a. S19A reuses encounters, not independent confirmation. Animals may recur. Excerpt boundaries and assignment can use information beyond the openings.

## Reproduce

Python 3.12.16, standard library, Bash, curl and diff. Use a clean checkout or the extracted archive. Omit the download loop and set `D` to an absolute external folder if both files are already present. Run with assertions enabled.

```bash
set -eo pipefail
cd experiments/clock-recovery
D="$(mktemp -d)"
while IFS="$(printf '\t')" read -r digest name url; do
  curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$D/$name"
done < inputs.tsv
python -I -B -m unittest discover -s .
python -I -B recover.py "$D" | diff -u scores.txt -
python -I -B ceiling.py "$D" | diff -u ceiling.txt -
python -I -B check.py "$D" | diff -u check.txt -
```

Expect 21 tests and three empty diffs. [Second calculation](check.py) shares the manifest check, then rebuilds CSV rows with rational conversion, screens all four-mark candidates with future marks removed, searches templates by full sorting, rematches by repeated minimum, compares every pair and reconstructs the two weighted gains and recovery rates. It checks maximum entry gains using changes in slope instead of searching forecast vertices. [Check output](check.txt). This checks the arithmetic, not the independence or identities of the animals.
