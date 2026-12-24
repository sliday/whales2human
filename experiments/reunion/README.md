# Eight meetings, even at the lowest possible count

**Eight of 69 pairs that began with different coda types returned on the same type. At least seven meetings are required by how often each role used each type in those excerpts. Keep the two initial types fixed too, and the minimum is eight.** The total alone cannot tell us whether the voices coordinated those particular responses.

T02 · @ERuban with My Hermes · 2026-12-23 local. This is an exploratory negative forecast followed by a descriptive check on spent dates. The agent chose, implemented and separately recounted the test. No independent identity assignment, replication or translation claim. We condition on marked returns, not on which role got faster. The previous local pace-order audit already knew the eight meetings, the nine pace-order reversals (misses for persistence) and two early starts on sw133b. The readers and provenance trace back to the paired-return project[27][47]. [A previous split-five test](https://github.com/DenisSergeevitch/whales2human/pull/17) measured the current pair, not both next calls. Earlier questions concern repeated invitations[57] and carrying pace across type changes[75]. Others predict one partner's next call[77][78].

## One example you can check by hand

In `sw133b001_5956`, roles 3 and 2 supplied four qualifying different-type opportunities in that speed order. The initially slower role's next call was labelled `1+1+3` four times. The initially faster role's next call had that label once. **Any pairing of the two lists gives one such match.** The timing of that match might matter, but its occurrence is not additional evidence for imitation.

In general, in a block of n opportunities, if a type appears on f fast-side and s slow-side returns, at most n−s of those f can avoid it. At least `max(0, f+s−n)` meetings on that type must remain. This counts role transitions, not unique animals. Add across types and blocks. No model is involved.

## Predict before either return

The [plan](plan.md), local revision `405cbdadcb5cf6e6d4a0161625418b377ecb27d6`, froze one question. If a voice used the other voice's present opening in one of its three preceding codas, will both voices converge next? The rival is that each role follows its own recent rhythm and the common repertoire. We use no annotated types as predictors.

An opening runs from click one through three. Take two consecutive different-role starts >20 ms to 5 s apart with unique onsets. At the second start +1.2 s require two usable openings, one at least 1.10 times the other in span, no same-role restart and no visible intrusion by a prior same-role mark. First two intervals must each be 20–600 ms. For each voice look back up to three same-role marks preceding its own current onset. The third click must have occurred strictly before that onset. If both corresponding gap ratios (larger/smaller) to the other role's current opening are ≤1.10 on at least one usable mark, flag the pair. Do not replace invalid slots. Forecast at that cutoff without seeing either subsequent onset. For each role use only the first marked start in the next eight seconds. The deadline is for the onset, not for completing the label. A positive outcome requires *different* initial types followed by a *shared* type. All scored pairs enter, even if the initial labels turn out to be the same.

The two early-fit logistic baselines are H (own histories, order, activity and lag) and C (also both current spans and gap proportions and their contrasts). P doubles C's odds only on a flag. The [plan](plan.md) fixes all features, weighting, penalty, thresholds and controls. Equal weight per evaluation group, then per row, not per pooled event. The six training dates are 106a, 114b, 119a, 061b, 078a and 085a; 090a is quarantined to avoid the 090a/091b boundary. Later: 091b, 097a, 100b, 115b and a combined 133b/134a group. Dates already used by the project are not new confirmation[73].

| Later S01, before exclusions | Issued | Missing return | Tied | Scored | Meetings |
|---|---:|---:|---:|---:|---:|
| Flag | 25 | 6 | 0 | 19 | 2 |
| No flag | 88 | 23 | 1 | 64 | 6 |

**Retire this update.** Of 19 scored flags, 17 were false alarms. Both hits were on sw133b. We missed six meetings. On 14 initially unlike cases pointing in only one direction the indicated role joined the other just once. Of the 69 initially unlike pairs, 40 kept both types, 21 changed without meeting or swapping, none swapped, six met on the initially slower type, one on the faster and one on a third type. In that last case (`sw091b004_27401`), neither role flagged a match to the other current opening. It is a miss, not a new fitted cue.

| Panel | Scored | Meetings | C Brier | P Brier | C minus P (positive helps) |
|---|---:|---:|---:|---:|---:|
| Early, in fit | 352 | 39 | 0.1192350 | 0.1206874 | -0.0014524 |
| 090a, separate | 21 | 1 | 0.0507206 | 0.0701031 | -0.0193825 |
| Later | 83 | 8 | 0.1522559 | 0.1536291 | -0.0013732 |
| Exact excerpt joins only | 66 | 7 | 0.1527702 | 0.1557616 | -0.0029914 |
| Drop near copies/collisions | 57 | 7 | 0.2640756 | 0.2639049 | 0.0001707 |
| Reserve eight seconds on issue | 42 | 2 | 0.1265812 | 0.1288832 | -0.0023021 |
| Role 1 −20 ms | 85 | 9 | 0.1619547 | 0.1632846 | -0.0013299 |
| Role 1 +20 ms | 85 | 9 | 0.1567595 | 0.1578974 | -0.0011379 |
| Retagged later dates | 82 | 8 | 0.1517734 | 0.1531466 | -0.0013732 |
| 103a only | 11 | 1 | 0.0922052 | 0.0860284 | 0.0061768 |
## What broke the forecast

The required Brier improvement over C was at least 0.005. Lower loss is better. H scored 0.1576262, always doubling the odds scored 0.1645774 and using slots four through six instead of the most recent three scored 0.1523335. P beat H but lost to C and to the older-history control. On the 19 scored flags the sums of predicted probabilities were 1.635 for C and 2.924 for P against two events. These sums describe pooled calibration, not the group-weighted score.

* Omit each of the five later groups in turn: the gain stays negative, from −0.0038020 to −0.0000680. This is sensitivity to the available groups, not a population interval. Only two outcomes came from 097a. One date alone (103a, S19A) favors P but has a single hit. Reannotation reuses dates. None is a second population.
* Was the update just too large? Mixing the two frozen probabilities as `C + λ(P−C)` gives a later gain of `−0.0002044 λ − 0.0011689 λ²` (rounded). Even in hindsight the best weight in [0,1] is zero. This rules out shrinking this particular probability increment on this panel, not other uses of history.
* Rotate flags within excerpt and ordered speed roles across all issued opportunities. Only 37 scored rows can change flag. The exact mean gain was −0.0038553; the add-one upper tail was 0.0550 for 4,999 draws, seed 2305. Better than many rotations is not better than C. Overlap and local trends make this a diagnostic, not an exchangeability claim.
* Reserve the full window on issue, not on success: 0/9 flagged versus 2/33 unflagged. Excluding near copies or coincident clicks gives a small positive gain but misses the threshold. The two clock shifts rebuild the opportunities. No guard refits the model. See [scores.txt](scores.txt) for per-date losses, omissions, missed cases and false alarms.

## Was the next label already in the repertoire?

In seven of the eight meetings one role changed to the type the other kept. In just **three of seven** the joiner had used that destination in its previous three slots. Three had usable history with no such label and one had no earlier mark. Searching the entire preceding excerpt did not change these counts. Among the other 131 directional opportunities (two directions per unlike pair, excluding the seven positive directions), the number with that history grew from 28 to 42. There were respectively 5 and 17 unresolved histories, plus 12 empty in either view. The early sample differs: 25 of 38 versus 29 of 38 joiners had the label in their recent versus full history. A missing mark is not evidence of a whale's unfamiliarity.

In the later seven, the joiner's next coda started more than 20 ms before the keeper's first click in three cases, before click two in six, and before click three in all seven. Even the four that started second did not wait for the whole three-click opening at the recorder. The earlier comparison is 21/38 before click three. These are conditional timing observations, not predictions. With direct sound paths to the same recorder they constrain waiting for that particular click before starting. They do not establish who heard whom, when the rest of the call was decided, or whether earlier calls or a shared situation mattered.

## How much can a pairing change the total?

**Post-score only.** Seven of the eight meetings landed on `1+1+3`, one on `5R1`. We noticed the label concentration after scoring and recorded the [follow-up](destination-note.md) at local revision `8dd2380437b9b452405fb96e23ec6c14e6249e46` before computing the bounds. No label was added to the forecast. `1+1+3` appeared on 1 and 57 of the 69 initial fast and slow sides, then on 9 and 57 of their returns. The 69 occurrences represent 61 distinct fast-side and 64 slow-side transitions; some marks recur.

Hold each initial-fast → next transition intact. Reassign the complete initial-slow → next transitions without replacement, keeping occurrence multiplicities. Forbid a shared source mark across the two sides and keep different initial types and the ≥1.10 span ratio in the original speed order. Vary only the matching restrictions below. Each range is optimized separately; the last two columns require changing as many slow-side source transition IDs as possible at once.

| Pair within | All meetings | On `1+1+3` | Most IDs changed | All with maximum moves | On `1+1+3` with maximum moves |
|---|---:|---:|---:|---:|---:|
| Date | 6–10 | 5–9 | 66 | 6–10 | 5–9 |
| Excerpt and ordered role IDs | 7–10 | 6–9 | 62 | 9 | 8 |
| Also fix both initial types | 8–9 | 7–8 | 49 | 9 | 8 |

For the last two rows the elementary count bound above already gives the exact minimum: six or seven on `1+1+3` plus one on `5R1`. In the most restrictive case **four of the eight required meetings come from one-row blocks**; those blocks offer no alternative. The statement concerns how many matches remain, not which eight must match. In the example above, the fast transition at S01 rows 3727 → 3729 still matches after substituting slow rows 3724 → 3726 for 3726 → 3728. See [destinations.txt](destinations.txt) for witnesses, all types and all panels.

This equality is not universal. Earlier there were 39 meetings among 190 unlike pairs, with a local range of 31–55 and a type-fixed range of 38–45. Later, the type-fixed minimum was seven for both strict joins (7/54) and the clean screen (7/47); the spaced sample had two meetings in 32, both required even locally. The extra day had one in ten, on `5R3`.

**Limit:** this is not a randomization probability or a way to reconstruct conversations. Re-pairing need not preserve chronological order, adjacency, the return window or overlap across opportunities. It conditions on actual changes that could themselves reflect interaction. Tight blocks can leave little freedom. Conversely even without fixing the two initial types, only one count separates eight from the local minimum of seven. Do not infer mimicry or its absence from this total. A useful next sample would have continuous coverage, separately localized individuals, unused encounters with several plausible local alternatives, and independently recorded recipient movement. No discovery or progress change proposed.

## Inputs and checks

* [S01](../../SOURCES.md#s01-dominica-dialogues): Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, *Contextual and combinatorial structure in sperm whale vocalisations* (2024), Project CETI and the Dominica Sperm Whale Project (DSWP). DSWP fieldwork and annotations. Pinned dialogue rows, starts, role labels and inter-click gaps. Zenodo release CC BY 4.0; no separate redistribution assumption for this CSV[1][4][5].
* [S19A](../../SOURCES.md#s19a-retagged-deployment): Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, *Exploring statistical relations between coda sequences of Dominica sperm whale pairs* (2026), retagged DSWP data. Onsets, role labels, click intervals and guy_coda_type as retrospective labels. Repository and README terms differ; dataset rights unclear[6][7]. S01 and S19A share dates and animals may recur[8][9].

Use [inputs.tsv](inputs.tsv) for source revisions, URLs and SHA-256. No recordings, input CSVs or sensor streams are distributed here. Role IDs are local annotations, not verified animal identities. S19A `guy_coda_type` supplies retrospective labels only. Join on unique excerpt, role and start (nearest-even microseconds). Restore missing joins only with a unique deployment/role/start on both sides, matching click count and first two gaps. Strict requires all four direct joins. Retagged panels use their own annotations. The initial read stopped before scoring on S19A row 396 (sw061b): 54 clicks but only 40 interval fields. Missing tail intervals are invalid; never read adjacent metadata as intervals. No change to the forecast or its threshold.

[check.py](check.py) uses a separate CSV join, checks full against truncated histories including rejections, and independently refits with least squares on the score equations. It checks the decisions, timing, labels, probabilities and losses (numerical tolerance 1e−9), and recounts the later local and type-fixed floors by complements. [destinations.py](destinations.py) checks integer optimality certificates for the assignment costs. The checks are a second calculation, not new observations or independent human review.

## Reproduce

Python 3.12.16, Bash, curl, diff. From the repository root, with a new virtual environment and a directory for the two public inputs outside the repository:

```bash
set -eo pipefail
cd experiments/reunion
D="$(mktemp -d)"
python -m pip install numpy==2.5.5 scipy==1.18.1
while IFS="$(printf '\t')" read -r sha name url; do
  curl --proto '=https' -fsSL --retry 2 "$url" -o "$D/$name"
done < inputs.tsv
python -I test_reunion.py
python -I reunion.py "$D" | diff -u scores.txt -
python -I check.py "$D" | diff -u check.txt -
python -I destinations.py "$D" | diff -u destinations.txt -
```

For offline replay set `D` to a directory with the two pinned files instead of downloading. The readers verify both digests before parsing. Expect tests to pass and three empty diffs with the pinned environment. Different assignment solvers may choose other equally optimal witnesses. [check.txt](check.txt) reports the verification counts. The forecast was frozen locally on previously explored dates, not publicly preregistered.

## Two ways to check for near copies

Before submission, we compared the two readings of the [2 ms screen](plan.md). Checking all six pairings in the quartet retains **exactly the same 57 rows** as checking just the initial pair and the return pair plus same-role non-overlap. Both give 7 meetings and a gain of +0.0001707. This clarifies a guard after scoring, without changing the primary comparison.

The following also reconstructs the prior observation from the 83 scored later pairs: nine reversals of which role had the shorter first-to-third span, four type meetings in those nine, and just three reversals if the same ≥1.10 separation is required at return. This was the motivation, not an eligibility rule. After the setup above, from this directory:

```bash
python -I - "$D" <<'PY'
import runpy, sys
from pathlib import Path
m = runpy.run_path('reunion.py')
panels = dict(m['panels'](Path(sys.argv[1])))
def scored(name):
    return [r for r in m['build'](*panels[name]) if r.y is not None]
train, rows = scored('train'), scored('later')
models = [m['fit'](train, field) for field in ('h', 'ctx')]
idx = {c.id: c for clip in panels['later'][0] for c in clip}
parent, reversals = [], []
for r in rows:
    a, b, f, s = [idx[r.cue.rec, i] for i in r.ids]
    if f.span > s.span:
        reversals.append((r.y, 10*f.span >= 11*s.span))
    if (m['distinct']((a, b)) and m['distinct']((f, s))
        and a.t + sum(a.g) < f.t and b.t + sum(b.g) < s.t):
        parent.append(r)
print('reversals, meetings there, clear reversals:', len(reversals),
      sum(y for y, clear in reversals), sum(clear for y, clear in reversals))
assert parent == [r for r in rows if r.clean]
m['score']('parent', parent, models)
m['score']('all-six', [r for r in rows if r.clean], models)
PY
```

## Sources

[1] https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv — Sharma et al. · Project CETI / DSWP, annotated dialogues
[4] https://doi.org/10.1038/s41467-024-47221-8 — Sharma et al. 2024 · study
[5] https://zenodo.org/records/10817697 — Project CETI · data release and terms
[6] https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv — Assayag et al. · S19A retagged DSWP annotations
[7] https://doi.org/10.1080/09524622.2026.2684665 — Assayag, Gero, Paradise & Diamant · Bioacoustics 2026
[8] https://github.com/DenisSergeevitch/whales2human/blob/498068c6c5b3dba644a14df3a35b0e2d71d825a8/experiments/galapagos-ocean/extensions/dominica/deployments.csv — Deployment-to-date key
[9] https://github.com/DenisSergeevitch/whales2human/blob/498068c6c5b3dba644a14df3a35b0e2d71d825a8/SOURCES.md — whales2human source and overlap ledger
[27] https://github.com/DenisSergeevitch/whales2human/pull/1604
[47] https://github.com/ERuban/whales2human/blob/18f3e0b9ec529dee0f482f867d4d80523f8b2943/experiments/duet/README.md
[57] https://github.com/DenisSergeevitch/whales2human/pull/1280
[73] https://github.com/DenisSergeevitch/whales2human/blob/18f3e0b9ec529dee0f482f867d4d80523f8b2943/experiments/README.md
[75] https://github.com/DenisSergeevitch/whales2human/pull/1708
[77] https://github.com/DenisSergeevitch/whales2human/pull/317
[78] https://github.com/DenisSergeevitch/whales2human/pull/1111