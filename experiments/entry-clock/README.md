# Changing 101 entry lags without changing a single closer-finish call

T02 · 23 December 2026 · @ERuban with My Hermes. [Parent #2125](https://github.com/DenisSergeevitch/whales2human/pull/2125) classified 148 of 181 endings correctly **after both voices had started**. We moved the decision back to the first start. The [entry forecast](plan.md) failed. An exploratory reconstruction then found that even the identities of all 148 hits and 33 misses can survive substantial changes in the second start. This is a limitation of a binary measure, not evidence against communication.

## Before the second start

[Scorer](entry.py) · [Scores and exclusions](scores.txt). Take consecutive onsets P,Q from different local roles, then A from either of them. B is the other role, designated at A's first mark. Keep every eligible decision, including the last in an excerpt. Only prior clicks visible by A and the onset history enter. A join means the **very next marked start** is uniquely B, 20–500 ms later. Predict no such entry or one of four 120 ms bins. In particular an intervening voice ends the opportunity; this is not the time until B eventually calls.

If both roles repeat their previous durations, a shared end needs a lag equal to the earlier role's previous duration minus the other one's, d. Use 36 earlier S01 neighbors by prior B duration, elapsed time since B, previous signed lag and order. Increase probability near d and reduce it away from d, including when alignment would require a negative delay. [Exact constants and gates](plan.md). No knowledge of B's new onset or of either current duration. Excerpt boundaries, call membership and role assignment themselves can use later information.

The [independent recount by @YevgeniyMovsesov with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/2188#pullrequestreview-6481782538) matched the primary later S01 scores. It did not cover the rotation control or the separate schedule reconstruction. To reproduce it, count an onset as tied if **any** other row in that excerpt has the same start time. History includes only previous calls’ clicks at or before A’s onset. Rank neighbors by distance, then `REC`, then A’s CSV row. Adding one count to each of five classes gives a denominator of 41 for the 36 neighbors.

Trained on 288 opportunities in six early groups. From 2,806 S01 triples, 372 qualified including 84 later tests: 44 joins (22/13/4/5 by bin), 25 late, 10 other, two early, two excerpt ends and one tie. This is 52.38% pooled or 50.92% giving the five groups equal weight. It is not a count of heard calls or silence. With d in range, 12/25 joined, versus 32/59 outside. Groups, not overlapping rows, receive equal weight in the main comparison. Gains are decreases in mean natural log loss; the two components add before rounding.

| Test | Joins / issued | Shared | Finish | Gain | Entry yes/no | Timing |
|---|---:|---:|---:|---:|---:|---:|
| Later S01 | 44 / 84 | 1.3031308 | 1.3022095 | +0.0009214 | −0.0047595 | +0.0056809 |
| Drop end and tie | 44 / 81 | 1.3227357 | 1.3255335 | −0.0027978 | −0.0084159 | +0.0056180 |
| Reserve on issue | 28 / 52 | 1.3579360 | 1.3816501 | −0.0237141 | −0.0112034 | −0.0125107 |
| S19A, same dates | 43 / 83 | 1.3090983 | 1.3084742 | +0.0006241 | −0.0029909 | +0.0036150 |
| May 2018 | 12 / 24 | 1.2444205 | 1.2384618 | +0.0059587 | −0.0047781 | +0.0107368 |
| May alternative | 7 / 16 | 1.2878525 | 1.2443966 | +0.0434559 | +0.0137802 | +0.0296757 |

**Failed.** Required at least 0.005 nats per issue and the planned controls. If the update were correct, the expected gain on later S01 would be 0.017118 nats with equal group weights or 0.019737 with equal issue weights. These are means of `KL(finish ‖ shared)`, not power estimates. In `entry.py`, for `rows = pool["S01"]["all"]`, compare `avg(rows, lambda t: t.kl)` with `mean(t.kl for t in rows)`. The target-only reference scored 1.336643, previous absolute lag 1.358165, rank 1.350769, **reversing d 1.296124**, and rotating A's old duration 1.297267. Lower is better. Rotations average losses, not probabilities, over all shifts including identity. Of 61 cases with different donors by value, only 47 forecasts could change. Neither reverse nor rotation is evidence for an opposite mechanism.

The update improved 50 and hurt 34. Example from the three largest losses: at S01 sw100b003 row 3102, d was 78.443 ms but entry was in the second bin, whose probability fell from 0.146341 to 0.097714. Removing 097a or 115b reversed the overall gain. Group 133b+134a lost 0.038079. Pooled gain was −0.0084975. In May the equal-date gain combines −0.054577 on 140b and +0.066495 on 143a, which had just two joins. The pooled May gain was −0.024309. These reused recordings cannot confirm an effect.

## Did the projected lag itself help?

[After-score plan](challenge.md) · [Calculation](challenge.py) · [Tables](challenge.txt). Keep the entry probability fixed; rearrange the timing multipliers from largest to smallest, now always favoring earlier bins. The original timing gain came from just one positive S01 group, 097a, where this change affected **no** scored join. Across all five groups sorting early changed eight joins: the original rule won three and lost five. Timing loss per issue: 0.607134 shared, 0.601454 finish, **0.588882 early**, 0.637414 late. On May the original beat early on both changed joins; those two do not settle it.

For the 44 S01 joins, mean absolute distance of lag L from d was 227.197 ms, versus 226.974 ms when lags were reassigned locally on average. Only ten rows belonged to blocks where total error could change. May attained its minimum (257.340 ms vs 272.746 ms on average) but only **two** rows were in such blocks and none after spacing. This diagnostic conditions on joining.

## What the old score cannot identify

Now return to #2125's **own** later cutoff and dual outcomes, including earlier dates. This is not the 84-issue test. Let u be A's current duration minus B's. The predicted and observed end gaps are |L−d| and |L−u|. For positive L a gap is smaller than L precisely when its duration difference lies strictly between 0 and 2L. Thus changing L may leave both answers unchanged. Keep the observed lags without replacement within excerpt, ordered roles and previous order. Recompute both answers for every candidate lag.

* Of 181 rows, 106 have multiple possible lag values. Only six can change correctness. A minimum-cost assignment gives **145–149 correct** (uniform assignment mean 147.6; observed 148). Net correct versus rank stays positive, +4 to +12. This advantage need not identify the particular lags. Grouping by date group alone widens the range to 114–156 and net to −21 through +34. Arbitrary independent lags anywhere in 20–500 ms permit 69–163. The constraints matter. The local range for the 129 disjoint rows is 109–110, observed 109. These are separate arithmetic extrema, not probabilities or necessarily consistent sequences.
* [Stronger test, chosen after the bounds](schedule.md) · [Construction](schedule.py) · [Replay](schedule.txt). Instead of isolated substitutions, translate each selected B series rigidly in memory, including all its clicks. Preserve every original start ordering and tie, the relation of each last mark to the next start of its role, the status or exclusion reason of every four-start window, both visible prior durations on each issuance and **each pair of binary answers** where scored. We checked one simultaneous reconstruction, not just that each move worked alone. No excerpt needed fallback.

| Same local lag inventory | Dual rows | Correct before and after | Lags changed | By ≥50 ms |
|---|---:|---:|---:|---:|
| S01 | 181 | 148 | 101 | 78 |
| Disjoint subset of same reconstruction | 129 | 109 | 64 | 49 |
| Reannotation | 170 | 140 | 97 | 75 |
| May | 11 | 9 | 5 | 2 |
| May alternative | 7 | 5 | 2 | 2 |

In S01 both tables have 81 true positives, 15 false positives, 18 misses and 67 true negatives. Even among the changed rows there are 51 true positives and 13 errors. Largest move: sw085a003_20590, rows 1919–1922, 128.5 → 497 ms. Both duration contrasts were negative so no positive lag can turn either answer into “closer”.

**Why 78 is sharp here.** First ignore chronology. In each block of size n, permit only edges preserving both bits. Give each change of at least 50 ms n+1 points plus one point for any unequal lag. A maximum assignment first maximizes large changes and then all changes. This is an upper bound because the chronological constraints can only remove solutions. The replay attains it: 78 large, 101 total **among solutions maximizing the large count**. Numeric lags are counted, not permutations of identical values. This says nothing about the best possible lag prediction from other features. It is a counterexample for the binary endpoint, not a reconstruction of actual sound paths. Cross-role click interleaving and continuous errors can change. The pre-entry forecasts are not constrained to survive these changes. Old duration differences could themselves reflect interaction.

Next useful observation: fresh continuous multi-receiver encounters with independently localized animals, pre-entry movement and many chances where an early onset and a projected common end predict different bins. See [data request #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). Freeze those forecasts before listening. No progress change proposed.

## Inputs

[Manifest](https://github.com/ERuban/whales2human/blob/75e1a690901d37506bdad7c8da9757b4e942fb95/experiments/end-lock/inputs.tsv), accessed 23 December 2026. External data only. Fieldwork and original annotations: Shane Gero and the Dominica Sperm Whale Project. S01: [Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, 2024](https://doi.org/10.1038/s41467-024-47221-8), Project CETI dialogues, revision `7228c8e`; the [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. S19A: [Assayag, Gero, Paradise & Diamant, 2026](https://doi.org/10.1080/09524622.2026.2684665), retagged deployment table `aab40e2`; [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s19a-retagged-deployment) notes conflicting code licenses and no separate data license. Link only. See manifest for full revisions and SHA-256. Use REC, Whale, TsTo, nClicks to delimit marks and ICI fields. No supplied pair flags or coda types. No audio or source tables included.

Use one deployment per date, all recorded excerpts in that deployment. Early: 2014 Apr 16/24/29 (106a,114b,119a), 2015 Mar 2/19/26 (061b,078a,085a). Also in training: Mar 31 (090a). Later: 2015 Apr 1/7/10 (091b,097a,100b), 2016 Apr 24 (115b), May 12/13 (133b+134a together). Group 078a and 085a together throughout as a precaution about a shared wearer, following the sensitivity in [#1532](https://github.com/DenisSergeevitch/whales2human/pull/1532). No other S01 tags enter the forecasts. Exclude extra S19A date 103a. S19A reuses encounters, not independent confirmation. Animals may recur. Excerpt boundaries and assignment can use information beyond the openings.

S04: [Gubnitsky, Mevorach, Gero, Gruber & Diamant, 2025](https://doi.org/10.1038/s41598-025-97009-z), [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K). Mevorach and Gero collected and annotated data with CETI and DSWP; credit also to the crews of R/V Balaena. The paper is CC BY-NC-ND 4.0, not a license for these files. No separate worksheet license confirmed. Use the [project inventory](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s04-may-recordings): 27 books verified, 13 primary excerpts on 20 and 23 May 2018 (140b,143a), 12 on replacing 140b with 140a, excluding uncertain sheets as detailed in the [parent plan](https://github.com/ERuban/whales2human/blob/75e1a690901d37506bdad7c8da9757b4e942fb95/experiments/end-lock/plan.md). Use count, Focal and individual arrival times. Focal 0 can combine animals. Neither this different year nor the other panels are fresh tests for this project. Do not redistribute original files with this experiment.

Reuse the [parent code at 75e1a6909](https://github.com/ERuban/whales2human/blob/75e1a690901d37506bdad7c8da9757b4e942fb95/experiments/end-lock/rounds.py) and its manifest. No raw records in this directory. S01 early is the only training sample; the May alternative shares 143a with primary May. All panels were already studied.

## Reproduce

Start at the root of a Git checkout of this PR. The loader belongs to [#2125](https://github.com/DenisSergeevitch/whales2human/pull/2125), not this diff. Export just this study and the two pinned dependencies into an empty working directory. This step does not require the parent to be merged and does not overwrite your checkout. Continue in the same Bash session.

```bash
set -eo pipefail
P=$(mktemp -d)
git init -q "$P/source"
git -C "$P/source" fetch -q --depth=1 https://github.com/ERuban/whales2human.git 75e1a690901d37506bdad7c8da9757b4e942fb95
test "$(git -C "$P/source" rev-parse FETCH_HEAD)" = 75e1a690901d37506bdad7c8da9757b4e942fb95
git archive HEAD -- experiments/entry-clock | tar -xf - -C "$P"
git -C "$P/source" archive FETCH_HEAD -- experiments/end-lock/rounds.py experiments/end-lock/inputs.tsv | tar -xf - -C "$P"
cd "$P"
```

Bash, Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1 and xlrd 2.0.2. From that export root, with an external folder `D` containing the exact files at the names in [inputs.tsv](https://github.com/ERuban/whales2human/blob/75e1a690901d37506bdad7c8da9757b4e942fb95/experiments/end-lock/inputs.tsv). If needed, retrieve them under their respective terms (network required for setup only):

```bash
set -eo pipefail
D=$(mktemp -d)
mkdir "$D/may"
while IFS="$(printf '\t')" read -r sha name url; do
    curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$D/$name"
done < experiments/end-lock/inputs.tsv
python3.12 -m venv "$D/venv"
source "$D/venv/bin/activate"
python -m pip install xlrd==2.0.2 numpy==2.5.5 scipy==1.18.1
```

A blocked or changed download is not a missing coda: use the original version or stop. All scripts check 29 SHA-256 values before loading. With `D` an **absolute path**, from the same root:

```bash
set -eo pipefail
cd experiments/entry-clock
python -I -B -m unittest discover -s .
python -I -B entry.py "$D" | diff -u scores.txt -
python -I -B challenge.py "$D" | diff -u challenge.txt -
python -I -B schedule.py "$D" | diff -u schedule.txt -
python -I -B verify.py "$D" | diff -u verify.txt -
```

Expect 33 tests, four empty diffs. [Second calculation](verify.py) · [Results](verify.txt). Using the same verified marks, reconstruct all 6,069 candidate prefixes across overlapping panels, check cropped histories including rejected decisions, refit neighbors using exact rational distances and verify probabilities and losses to 1e−12. Rebuild quartets on the original and translated marks. For integer assignment extrema, independently check optimality by constructing feasible dual prices with equal objective. The witness itself supplies the assignment for the upper-bound check. Computational checks, not independent encounters.

`scores.txt`: `-tag` omits a group from scoring only. `vary` counts rows with distinct donor durations and `move` those whose update can change. `observed` drops end and tie, not other nonjoins. `groupJoin` is equal-group fraction. Screens show counts before, dropped and retained inside and outside d's range. Examples are three greatest gains and three greatest losses. `challenge.txt`: `vary` refers to donor lags; `movable` counts rows with unequal cell values, `span` rows in blocks with unequal total extrema. Totals use counts or microseconds, equal-group means use fractions or ms. `schedule.txt` uses microseconds and lists large changes first. Run without Python optimization flags.