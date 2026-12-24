# Predicting a closer finish without adjusting either duration

T02 measurement and forecast audit · 23 Dec 2026 · @ERuban with My Hermes. **The proposed adjustment failed.** At the second start, the later role's last marked click was predicted better by repeating its previous duration than by correcting half the change in relative start time. A separate, exploratory result: just projecting *both* old durations from the new starts correctly classified **148/181** finishes as closer or not. That is not 148 coordinated responses.

## Decision and target

[Local plan](plan.md) · [Code](rounds.py) · [Scores and miss locators](scores.txt). Compare two consecutive rounds with two local roles in a single excerpt. Call the earlier role in the second round A and the later B. The first round may have the opposite order. Require four adjacent, uniquely timed starts, within-round gaps of 20–500 ms and 1–8 s between rounds. At B's onset the two prior series must each have at least three visible marks with 20–600 ms gaps and 600 ms of inactivity. Their visible durations are pA and pB. The new onset lag L is positive; the old lag L0 is signed in **current** B minus A order. Up to this point no current intervals or future marks enter. Predict the duration of B, not whether B starts. The schedule of the prediction is fixed before analysis, but it **uses B's onset** and does not qualify as a pre-entry listener test.

For a change s = L − L0, split a hypothetical correction equally: B shortens by s/2, A would lengthen by s/2. We score B against repeating pB, also showing full, reverse, lag-only and partner baselines. Floor at zero. Use last annotated marks, not known physical boundaries. Score only complete B series with at least three marks and all intervals 20–600 ms; A may be incomplete. Mean absolute errors in ms, average within group and then equally across groups, raw counts otherwise. No model fitting. Predictions and competing controls were fixed before forming these quartets, on repeatedly studied dates; no public preregistration. See the plan for prior work, grouping and decision gates.

| Panel | B scored / issued | Groups | Repeat | Half | Wins / losses vs repeat |
| --- | ---: | ---: | ---: | ---: | ---: |
| S01 | 182 / 182 | 11 | 53.510 | 107.246 | 34 / 148 |
| Same order | 119 / 119 | 10 | 58.204 | 85.714 | 27 / 92 |
| Switched | 63 / 63 | 9 | 49.858 | 180.776 | 7 / 56 |
| Reserved disjointly | 129 / 129 | 11 | 47.481 | 114.004 | 23 / 106 |
| S19A reannotation | 175 / 176 | 11 | 50.499 | 107.831 | 31 / 144 |
| May 2018 | 12 / 12 | 2 | 13.483 | 73.288 | 1 / 11 |
| May alternate | 7 / 7 | 2 | 41.974 | 96.061 | 2 / 5 |

Of 2,681 S01 windows, 34 had ties, 1,631 failed role requirements, 829 failed within-round lag, two the gap and three history. No qualifying history gained more marks. All 11 group omissions favored repeat by 47.735–64.139 ms, rather than the required 5 ms improvement from half. Only 114b favored half as a group, with one case. The most negative group was 100b (−113.749 ms gain). [After scoring](carry.md), we allowed any one shared fraction k from 0 to 1. Even in hindsight the maximum saving was only **1.052 ms**, at 721/35425 (about 2.04%); all reoptimized omissions saved less than 1.5 ms. [Calculation](carry.py) evaluates all floor and target crossings of a piecewise linear loss. This is an upper bound on this family here, not a population bound.

### Smaller corrections

Across the same 182 S01 cases, **every fixed correction from 10% through 100% raised mean absolute error** relative to repeating B’s previous duration. The best in that range was 10%: 57.290 vs 53.510 ms, weighting groups equally. Dropping each group in turn and choosing the best fraction again still cost 2.427–5.164 ms.

The 10% cutoff came from [@sergey-nechaev’s post-score review with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/2125#issuecomment-7996470994). Resampling groups shows how the best-fitting fraction varies. It does not tell us how long B would have called without a response or rule out occasional adjustments.

## Drift and convergence are different questions

One S01 A outcome was unusable, leaving 181 dual outcomes. With actual durations a and b, a protected offset means small **change** in signed separation: |s + (b−pB) − (a−pA)|. It averaged 192.086 ms at last marks versus 180.549 ms at starts. Mirroring the duration changes gave 212.414 ms, but rotating intact changes across same-excerpt, ordered-role, previous-order blocks gave **189.545 ms**, better than the real alignment. Only 106 rows could change their duration difference. The overall protection criterion fails. On switches alone the 8.605 ms drift reduction beat rotation by only 0.105 ms, becoming −0.061 ms versus rotation on reannotation.

A closer finish instead means |L+b−a| < L **within the current round**. It occurred in 99/181, even though the group-weighted mean absolute gap grew from 210.184 to 229.806 ms. The first forecast miss (S01 `sw061b001_124`, rows 9/10/11/12) illustrates why not to equate the two: the gap closed from 139.700 to just 0.029 ms in the annotations. Repeating old durations already predicted narrowing, to 113.263 ms. Half made B's duration error **worse**, 81.758 vs 17.192 ms. Near coincidence could include shared marks or timing artifacts; it does not demonstrate physical synchrony.

## What was predictable? Exploratory only

[First follow-up](carry.md) · [Results](carry.txt) · [Second follow-up](specificity.md) · [Code](specificity.py) · [Checks by subset and group](specificity.txt). Chosen after seeing the results specified in each note. Predict narrowing if **0 < pA−pB < 2L**. A has to outlast B, but not by so much that the gap reopens on the opposite side. This follows directly by projecting the old durations, without knowing the new endings.

* S01: 81 true positives, 15 false positives, 18 false negatives, 67 true negatives. Pooled accuracy 81.77%; **79.77%** giving groups equal weight, versus 53.83% for always and 46.17% for never. Rank alone (pA > pB) got 76.89%. The exact lag mattered on just 13 overshoot decisions: 11 corrections, two new errors. Substituting |L0| got 74.59%. Each S01 group omission still favored exact lag over both rules. It enters the definition of success, so this is partly geometry.
* Rotating previous durations together within excerpt, ordered roles and previous order gave 76.49%. Only 49 rows across five groups could change their binary vote; on those rows alone 72.00% vs 53.81%, with weights recomputed. Same-role persistence or a common situation could produce this. The 132 immovable votes are not an informative pairing test.
* Disjoint: 109/129, group accuracy 79.44%. Excluding near copies and close marks retrospectively: 97/122, 81.36%. Dropping groups with fewer than five dual cases leaves 72.18% across eight groups. On 106a only 2/8 were correct. On S19A 140/170 were correct. May had 9/11, but rank and old lag gave identical answers there and on the alternate view (5/7). **The added value of exact lag was not testable in May.**

Reversing only L makes observed endpoints look 51.838 ms better in real order. But keeping order and rotating intact *current* durations between local pairs still gives a 51.684 ms advantage. The residual **0.154 ms** changes sign under omission (−2.071 to +2.765 ms). Allowing different orders while preserving the two roles gives 41.9235 ms. Thus the mirror alone is not diagnostic of tuning to this particular lag. All rotation results average losses or indicators over all cyclic shifts including identity; not the loss of an average forecast. Blocks are reformed per subset. Donors can share observations or come from the future. These offline contrasts do not preserve full chronology and are not randomization tests.

## Are there two physical sources?

[Alternate-recorder check](tags.py) · [Output](tags.txt). Match by opening intervals and a local offset mode without using series endings. Of 181 complete S01 quartets, 12 also had four ordered usable links in a second tag. Signs of drift saving agreed for all 12, but 11 came from 090a. Neither ±10 s displacement gave a quartet. Requiring different openings and different inter-recorder offsets for the roles in both rounds plus stable offsets through each series left **one** quartet (091b), short of ten over two dates. This is insufficient to establish measurement stability. The two recordings are not two encounters. No independent localization, continuous detection guarantee, movement controls, proof of hearing, identity, causality or translation. Do not move a discovery or listener milestone. The useful new data would be independently localized starts and ends in fresh encounters where rank and the overshoot rule disagree, with movement and propagation measured.

## Inputs

[Manifest](inputs.tsv), accessed 23 December 2026. External data only. Fieldwork and original annotations: Shane Gero and the Dominica Sperm Whale Project. S01: [Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, 2024](https://doi.org/10.1038/s41467-024-47221-8), Project CETI dialogues, revision `7228c8e`; the [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. S19A: [Assayag, Gero, Paradise & Diamant, 2026](https://doi.org/10.1080/09524622.2026.2684665), retagged deployment table `aab40e2`; [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s19a-retagged-deployment) notes conflicting code licenses and no separate data license. Link only. See manifest for full revisions and SHA-256. Use REC, Whale, TsTo, nClicks to delimit marks and ICI fields. No supplied pair flags or coda types. No audio or source tables included.

Use one deployment per date, all recorded excerpts in that deployment. Early: 2014 Apr 16/24/29 (106a,114b,119a), 2015 Mar 2/19/26 (061b,078a,085a). Also earlier here: Mar 31 (090a). Later: 2015 Apr 1/7/10 (091b,097a,100b), 2016 Apr 24 (115b), May 12/13 (133b+134a together). Group 078a and 085a together throughout as a precaution about a shared wearer, following the sensitivity in [#1532](https://github.com/DenisSergeevitch/whales2human/pull/1532). Other S01 tags are used only in the recorder check. Exclude extra S19A date 103a. S19A reuses encounters, not independent confirmation. Animals may recur. Excerpt boundaries and assignment can use information beyond the openings.

S04: [Gubnitsky, Mevorach, Gero, Gruber & Diamant, 2025](https://doi.org/10.1038/s41598-025-97009-z), [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K). Mevorach and Gero collected and annotated data with CETI and DSWP; credit also to the crews of R/V Balaena. The paper is CC BY-NC-ND 4.0, not a license for these files. No separate worksheet license confirmed. Use the [project inventory](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s04-may-recordings): 27 books verified, 13 primary excerpts on 20 and 23 May 2018 (140b,143a), 12 on replacing 140b with 140a, excluding uncertain sheets as detailed in the plan. Use count, Focal and individual arrival times. Focal 0 can combine animals. Neither this different year nor the other panels are fresh tests for this project. Do not redistribute original files with this experiment.

## Reproduce

Bash, Python 3.12.16 and xlrd 2.0.2. From the project or unpacked archive root, with an external folder `D` containing the exact files at the names in [inputs.tsv](inputs.tsv). If needed, retrieve them under their respective terms (network required for setup only):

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

A blocked or changed download is not a missing coda: use the original version or stop. All scripts check 29 SHA-256 values before loading. With `D` an **absolute path**, from the same root:

```bash
set -eo pipefail
cd experiments/end-lock
python -I -B -m unittest discover -s .
python -I -B rounds.py "$D" | diff -u scores.txt -
python -I -B tags.py "$D" | diff -u tags.txt -
python -I -B carry.py "$D" | diff -u carry.txt -
python -I -B specificity.py "$D" | diff -u specificity.txt -
python -I -B check.py "$D" | diff -u check.txt -
```

Expect 36 tests and five empty diffs. [Independent arithmetic](check.py) · [Output](check.txt). Re-read the verified inputs using rational conversion and reconstruct the windows, including rejections. Check eligibility against cropped prefixes on all 5,794 windows across the four overlapping panels. Verify reservations, errors, bounds by slope sweep and rotation averages by explicit shifts. The checker shares the manifest verifier and some structures and subset predicates. This is a computation check, not new data. In scores.txt, extended counts later extensions of history marks; W/T/L compare half to repeat. Miss locators list P/Q/A/B rows in time order including the header in row numbering. In carry.txt, table order is both / prior only / actual only / neither. In specificity.txt, W/L are changes relative to each comparator, not overall hits and misses. Display rounding is after aggregation.

For the [review check](#smaller-corrections) only, use a separate copy of this directory. In `carry.py` → `best`, replace `{F(0), F(1)}` with `{F(1, 10), F(1)}` and `if 0 < k < 1:` with `if F(1, 10) < k < 1:`. This checks both endpoints and every interior crossing, not a grid. Run `python -I -B carry.py "$D"` there. In S01 expect `all B 182 k 1/10 max_gain_ms -3.7796`; the 11 `omit/` rows all choose `1/10` with gains from −5.1635 to −2.4268 ms. Negative gain means higher error. The original replay above is unchanged.
