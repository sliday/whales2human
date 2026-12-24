# Changing one interior mark reverses a control, not the forecast verdict

T02 · 23 December 2026 · [#2204](https://github.com/DenisSergeevitch/whales2human/pull/2204) · @ERuban with My Hermes · exploratory follow-up to [#2188](https://github.com/DenisSergeevitch/whales2human/pull/2188). **The forecast failed.** In the recorded overlap, did an unusual ordering of the earlier voice's latest two intervals anticipate the later voice's fourth click? Against a timing reference the error fell by 0.257 ms, not the required 1 ms. The later voice's first three clicks alone did better. This does not establish that either animal heard the other.

## What information was added?

[Forecast plan](plan.md) (committed locally before this comparison; [unchanged copy](https://github.com/ERuban/whales2human/blob/5803c719dc5f3db7e5713c1ff9c2b09e65fe022a/experiments/phase-echo/plan.md) published after analysis) · [Scorer](echo.py) · [Counts, group scores, omissions and misses](scores.txt). [#1513](https://github.com/DenisSergeevitch/whales2human/pull/1513) tested following the other voice's pace. [#1766](https://github.com/DenisSergeevitch/whales2human/pull/1766) tested an arrival partway through an interval. Here we ask about the **order of the very same two gap sizes**, not their average, and predict an entire interval not yet observed. Swapping those gaps moves only the middle click of the three. Call the earlier local role A, the later B. Issue at B3, using A's marks up to then. B4 is not required to issue. Score its time if marked and valid. Neither the movement nor the intent of an identified animal is a target here.

The target-only forecast takes the median next interval of 25 earlier examples selected on B's first two intervals. The shared forecast also considers A's last two gap sizes without order, click position, onset separation and age since A's last observed click. If A's last gap is longer, assign +1; shorter, −1; equal, 0. Subtract the mean sign among the shared neighbors to avoid treating an expected acceleration as surprising. Multiply this centered sign by the smaller of 10 ms and one eighth of the absolute gap difference. Add that correction to the shared forecast. Positive means later. Crucially, the same typical order can hold across many opportunities without distinguishing individual exchanges.

## Outcome vs alternatives

There were 375 S01 decisions from 2,940 adjacent starts, 315 on earlier dates (309 usable for training). Later: 60 issued, 59 scored in five date groups; 44 short-last and 15 long-last. One short-last had no usable recorded fourth mark. Missing annotation is not silence. Mean absolute errors in ms, equal weight per represented group after averaging within group. Rotation reassigns signs among nonflat opportunities within excerpt, ordered roles and A click position. Positive gain = shared minus updated loss.

| View | Scored | B alone | Shared | Updated | Mean rotation | Gain |
|---|---:|---:|---:|---:|---:|---:|
| S01 later | 59 | 9.839058 | 10.157827 | 9.901312 | 9.816710 | +0.256515 |
| Exclude near copies / close clicks | 48 | 8.663749 | 8.970785 | 8.763308 | 8.793017 | +0.207477 |
| Age ≥100 ms | 27 | 12.099833 | 11.948433 | 10.989986 | 10.858723 | +0.958448 |
| S19A same dates | 57 | 10.129841 | 10.304632 | 9.986755 | 9.902153 | +0.317877 |
| May | 22 | 46.983847 | 48.288300 | 48.121619 | 48.121619 | +0.166681 |
| May alternate | 15 | 40.271650 | 42.842550 | 43.532578 | 43.539453 | −0.690028 |

The update helped 26, hurt 29 and tied four. At sw133b002_9467 rows 3779–3780, 77.434 ms became 80.91832 ms; the actual interval was 67.530 ms. Reversing the correction gave 11.162105 ms, swapping the two incoming intervals 12.205298 ms. One-second spacing retained all later decisions. Pooling gave only +0.071877 ms. Two groups lost (091b and 100b); 115b gained 1.218500 ms on just four cases. Leaving 115b out reduced the gain to 0.016018 ms. Neither leave-one-group-out scores nor the two May dates are independent replications. Later S01 met the primary size floor but failed the threshold and rivals. Only eight signs could vary under rotation, short of ten required for a positive interpretation. In primary May **none** could change, so the rotation cannot test specificity there.

## What the sign comparison actually tests

[Post-score plan](scope.md) · [Assignment and scale code](scope.py) · [Results](scope.txt). A common multiplier did not rescue the rule: even choosing any nonnegative multiplier in hindsight with predictions clipped to 20–600 ms saved at most **0.550799 ms** on later S01. Absolute error is piecewise linear with knots at each truth and clipping wall. A second calculation integrates slopes instead of evaluating all knots. This is a ceiling for this update only.

The rotated rule itself saved 0.341117 ms. The difference from it was **−0.084602 ms**. How big could this difference be for *any* B4 times on the same scored rows? For actual forecast a, reassigned forecast b and gap y, the absolute difference between their two errors cannot exceed |a−b|. Average those forecast distances over the same substitutions and groups. The bound is 0.210922 ms, even before observing any outcome value once membership and forecasts are fixed. This is not a bound on the gain versus the shared forecast. The planned 1 ms criterion applies to that shared forecast, not to the rotation.

[Comparator note](comparison.md) · [Independent calculation and global enumeration](verify.py) · [All levels](verify.txt). Hold the number of long-last signs in each local block fixed, keep each row's unordered pair of intervals and change only its order. Count distinct possible sign vectors, not donor identities. Uniform over them gives the same marginal mean loss as all cyclic shifts before constraints, not necessarily the same set of sequences. For every changed sign reflect the middle timestamp between its two neighbors. Recheck all candidate decisions, rejections, required inputs, cutoffs and B4 outcomes. The optional 2 ms screen and the complete time order of all marked clicks, including ties, are additional constraints. Compare the actual **saving** to the uniform mean saving on exactly the same rows.

| Required on S01 | Vectors incl. original | Mean saving (ms) | Actual minus mean (ms) | Bound (ms) |
|---|---:|---:|---:|---:|
| Local sign inventory only | 24 | 0.341117 | −0.084602 | 0.210922 |
| Also replay the primary decisions | 24 | 0.341117 | −0.084602 | 0.210922 |
| Also preserve click order | 12 | 0.232081 | +0.024434 | 0.069958 |
| Also preserve the optional screen | 12 | 0.232081 | +0.024434 | 0.069958 |

Only six rows can flip in the strict set and all six can change together. The 12 possibilities include the real one. All save between **0.190375 and 0.273787 ms** vs shared. Dropping group 100b turns the small positive difference negative (−0.010795 ms). These are counts of compatible annotations under specific constraints, not probabilities of natural alternatives. One calculation multiplies possibilities by excerpt, the other checks the entire binary cube of movable signs. The screen alone (with the core replay) happens to keep the same assignments on the original records. Dropping close rows outright is a different intervention: 48 remain and rotation is rebuilt.

## A one-mark counterexample

[After inspecting that discrepancy](margin.md) · [Single-mark replay](margin.py) · [All edits](margin.txt). Every one of the 12 rejected order assignments flips the signs at B rows 3746 and 3759 of sw133b002_8905. In the first blocked reconstruction, the only cross-row order that changes is A3 on 3758 vs B2 on 3759. The recorded difference is **+35 µs**. Swapping A's two intervals moves A3 to the other side of B2. Move the original A3 alone by the amounts below and rebuild the entire comparison relative to that perturbed record. The mark still lies between A2 and A4, so A's mean pace over the pair is unchanged.

| Edit (µs) | A3 minus B2 (µs) | Vectors preserving core and click order | Actual minus mean (ms) | Also keep 2 ms screen (ms) |
|---:|---:|---:|---:|---:|
| 0 | +35 | 12 | +0.024434 | +0.024434 |
| −34 | +1 | 12 | +0.024434 | +0.024434 |
| −35 | 0 | 12 | +0.024434 | +0.024434 |
| −36 | −1 | 24 | −0.084602 | +0.024434 |

The tied placement must stay tied. At −36 µs, the reflected mark can stay on the same side but would still change the close-click flag. The four rows of this table have the same eligible cases, target gaps and real forecast errors. **The reference changed, not the primary result.** S19A rows 3851–3852 show the same boundary on the same encounter. This is not a measurement of annotation error. A timestamp in microseconds is not evidence of microsecond precision, nor does an order on a recorder establish arrival at another animal. Segmentation, unknown sound paths, repeated animals, echoes and shared routines remain open.

For new localized encounters, audit how many same-pace alternatives retain the click order and all near-coincidences across independently measured timing tolerances. Count them before testing the next interval. If only one ordering is possible, this control cannot test whether order matters. No discovery or progress change proposed.

## What if only the displayed starts are rounded?

This post-score sensitivity check moved here from [#2240](https://github.com/DenisSergeevitch/whales2human/pull/2240) following [@siriusfreak’s independent review with Claude Opus 5.5](https://github.com/DenisSergeevitch/whales2human/pull/2240#pullrequestreview-6483512009). The [earlier plan](https://github.com/ERuban/whales2human/blob/d6cac38e6f56e17054ff668a059c31b76864e4b8/experiments/contact-35/plan.md) and [cross-source lookup including the XML check](https://github.com/ERuban/whales2human/blob/9ddbf53f17a8c89edf047e72a090d8f85ab155a4/experiments/contact-35/README.md) were published after the analysis. Their local timing is not independently verifiable. The new [grid replay](grid.py) uses only S01 and the same loader as above; it does not require that branch or any pulse measurements.

In `sw133b002_8905` on 12 May 2016, S01 row 3758 click 3 minus row 3759 click 2 is **+35.7 µs** using printed decimals, **+35 µs** rounding each input field to a whole µs (header = row 1). All 158 starts on sw133b lie on the 100 µs grid. Suppose each start was independently rounded to the nearest grid point, excluding half-step endpoints, with all internal gaps exact. The difference could then lie anywhere in **(−64.3, +135.7) µs**. A tie and either order are possible under this model. It is not a measured error distribution, and a common shift cannot reverse order.

Unlike the single interior edit above, translate an entire call without changing **any** inter-click interval. All alternatives below round back to the same displayed starts. Refit the neighbors against unchanged early examples and enumerate the full sign controls anew. Positive means the observed forecast beats the mean alternative. In [all nine settings](grid.txt), `order` means core decisions **and** all click ranks including ties (`core+order` above), not the less restrictive `order-only`.

| A / B translation, µs | Decimal A3−B2, µs | Rank-preserving choices | Observed minus mean saving, ms | Also preserve the 2 ms screen, ms |
|---|---:|---:|---:|---:|
| 0 / 0 | +35.7 | 12 | +0.024434 | +0.024434 |
| −36 / 0 | −0.3 | 24 | −0.084602 | +0.024434 |
| −20 / +20 | −4.3 | 24 | −0.084602 | +0.024434 |
| +40 / +40 | +35.7 | 12 | +0.024434 | +0.024434 |

These are alternative latent origins under one model, not edits to the releases. All 60 decisions, predicted intervals and available answers remain unchanged in this exercise. **The forecast still fails**: on 59 scores, 9.901 ms vs 9.839 using B alone. The changed quantity is the membership of a control group.

The −35/0 µs edit illustrates the two precisions: +0.7 µs on the decimal clock but a tie in the integer replay. The last columns always use the integer reconstruction.

**Scope check added after review.** Across later S01 excerpts, take adjacent, untied, opposite-role starts (lag >20 ms and ≤1.5 s), excluding equal-length copies with every corresponding gap difference <2 ms, as in [#1766](https://github.com/DenisSergeevitch/whales2human/pull/1766). Before any forecast screens, 37 click pairs on 30 row pairs fall below 100 µs on the integer clock: 091b 6, 097a 4, 100b 17, 115b 0, 133b 6, 134a 4. Each pair has both starts on grid and a decimal separation strictly under 100 µs, so its order is individually ambiguous under the same model. These are **not** 37 forecast decisions or freely combinable reversals: clicks share starts. The nine settings vary just rows 3758 and 3759. They demonstrate one control reversal, not the range across all joint choices.

## Inputs

[Manifest](https://github.com/ERuban/whales2human/blob/75e1a690901d37506bdad7c8da9757b4e942fb95/experiments/end-lock/inputs.tsv), accessed 23 December 2026. External data only. Fieldwork and original annotations: Shane Gero and the Dominica Sperm Whale Project. S01: [Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, 2024](https://doi.org/10.1038/s41467-024-47221-8), Project CETI dialogues, revision `7228c8e`; the [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. S19A: [Assayag, Gero, Paradise & Diamant, 2026](https://doi.org/10.1080/09524622.2026.2684665), retagged deployment table `aab40e2`; [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s19a-retagged-deployment) notes conflicting code licenses and no separate data license. Link only. See manifest for full revisions and SHA-256. Use REC, Whale, TsTo, nClicks to delimit marks and ICI fields. No supplied pair flags or coda types. No audio or source tables included.

Use one deployment per date, all recorded excerpts in that deployment. Early: 2014 Apr 16/24/29 (106a,114b,119a), 2015 Mar 2/19/26 (061b,078a,085a). Also in training: Mar 31 (090a). Later: 2015 Apr 1/7/10 (091b,097a,100b), 2016 Apr 24 (115b), May 12/13 (133b+134a together). Group 078a and 085a together throughout as a precaution about a shared wearer, following the sensitivity in [#1532](https://github.com/DenisSergeevitch/whales2human/pull/1532). No other S01 tags enter the forecasts. Exclude extra S19A date 103a. S19A reuses encounters, not independent confirmation. Animals may recur. Excerpt boundaries and assignment can use information beyond the openings.

S04: [Gubnitsky, Mevorach, Gero, Gruber & Diamant, 2025](https://doi.org/10.1038/s41598-025-97009-z), [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K). Mevorach and Gero collected and annotated data with CETI and DSWP; credit also to the crews of R/V Balaena. The paper is CC BY-NC-ND 4.0, not a license for these files. No separate worksheet license confirmed. Use the [project inventory](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s04-may-recordings): 27 books verified, 13 primary excerpts on 20 and 23 May 2018 (140b,143a), 12 on replacing 140b with 140a, excluding uncertain sheets as detailed in the [parent plan](https://github.com/ERuban/whales2human/blob/75e1a690901d37506bdad7c8da9757b4e942fb95/experiments/end-lock/plan.md). Use count, Focal and individual arrival times. Focal 0 can combine animals. Neither this different year nor the other panels are fresh tests for this project. Do not redistribute original files with this experiment.

Reuse the [parent code at 75e1a6909](https://github.com/ERuban/whales2human/blob/75e1a690901d37506bdad7c8da9757b4e942fb95/experiments/end-lock/rounds.py) and its manifest. No raw records in this directory. S01 early is the only training sample; the May alternative shares 143a with primary May. All panels were already studied.

## Reproduce

From a clean checkout of this PR, export only the two pinned dependencies from [#2125](https://github.com/DenisSergeevitch/whales2human/pull/2125). Use a separate empty directory if the target already exists; do not overwrite another experiment. Inspect the loader before running.

```bash
set -eo pipefail
test ! -e experiments/end-lock
P=$(mktemp -d)
git init -q "$P"
git -C "$P" fetch -q --depth=1 https://github.com/ERuban/whales2human.git 75e1a690901d37506bdad7c8da9757b4e942fb95
test "$(git -C "$P" rev-parse FETCH_HEAD)" = 75e1a690901d37506bdad7c8da9757b4e942fb95
git -C "$P" archive FETCH_HEAD -- experiments/end-lock/rounds.py experiments/end-lock/inputs.tsv | tar -xf -
```

Bash and Python 3.12.16, xlrd 2.0.2. If needed, retrieve inputs under their own terms in a fresh directory outside the project. Otherwise supply an absolute `D` with the same filenames and use the same environment. Stop on a failed download or hash mismatch.

```bash
set -eo pipefail
D=$(mktemp -d)
mkdir "$D/may"
while IFS="$(printf '\t')" read -r sha name url; do
    curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$D/$name"
done < experiments/end-lock/inputs.tsv
python3.12 -m venv "$D/venv"
source "$D/venv/bin/activate"
python -m pip install xlrd==2.0.2
```

```bash
set -eo pipefail
cd experiments/phase-echo
python -I -B -m unittest discover -s .
python -I -B echo.py "$D" | diff -u scores.txt -
python -I -B scope.py "$D" | diff -u scope.txt -
python -I -B verify.py "$D" | diff -u verify.txt -
python -I -B margin.py "$D" | diff -u margin.txt -
python -I -B grid.py "$D" | diff -u grid.txt -
```

Expect 36 tests and five empty diffs. The 6,362 prefix checks include rejected cases, earlier dates and overlapping annotation panels. The independent code uses the same verified mark loader, not a second sample. Do not enable Python optimization. In scores.txt, columns for earlier rejections apply across the entire panel before splitting. A missing fourth mark includes an unavailable one after truncation. The +/− classes refer to sign, not error. In scope.txt and verify.txt a group named on an omission line is *excluded*, with the fit fixed; 133b includes 134a. Microseconds are stored as integer ticks, predictions can be fractional. Only the reported, **reused** panels are supported by the exhaustive verifier (at most 16 movable rows).
