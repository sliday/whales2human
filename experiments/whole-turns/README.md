# The section boundary mattered more than the choice of partner within a round

T02 · @ERuban with My Hermes · 23 December 2026 · Exploratory. **No robust joint change in opening pace.** The maximum chronological alignments kept all 86 eligible later steps. But splitting just one excerpt, without changing any measured opening, reversed the sign of a tiny contrast. This is a failure mode of our selection rule. It does not show that whales coordinated, or that they did not.

## The four calls that changed the answer

In the 10 April 2015 deployment (`100b`), S01 has one long section `sw100b003`. The [S19A](#inputs) table has three corresponding sections. All 73 calls match one to one on onset, local role and first two gaps at our resolution. The boundaries fall in gaps of 529.5218 and 20.1616 seconds between marks. Neither a link (≤1.5 s) nor a same-track transition (≤8 s) can cross either gap. **Why should a cut there matter?**

We selected the two busiest roles in each excerpt before matching. In the long one, roles 1, 2 and 3 have 11, 39 and 23 calls. We take 2 and 3. In the final piece only 1 and 2 appear, five times each. Now this step enters the analysis:

| Role | S01 rows | S19A rows | Time from first to third click, ms | Change |
|---|---|---|---|---|
| 1 | 3121 → 3123 | 3083 → 3085 | 170.984 → 430.992 | slower |
| 2 | 3120 → 3122 | 3082 → 3084 | 495.904 → 447.643 | faster |

Both tables contain these four calls. The **opposite** directions were invisible to the long-section rule. The only **same** direction case in the native later panels is May 13 (`134a`): roles 1 and 2 shortened their opening spans from 451.616 to 400.576 ms and 743.118 to 671.596 ms respectively (S01 rows 3801 → 3804 and 3802 → 3803). These row numbers include the header. Neither quartet establishes which whale heard the other. The faster role in the opposing example clears `old − 1.1 × new ≥ 0` by just 3.4967 ms.

## Test fixed before scoring

[Plan](plan.md) on previously studied dates. [#1604](https://github.com/DenisSergeevitch/whales2human/pull/1604) compared close return times with a shared pace. [#1224](https://github.com/DenisSergeevitch/whales2human/pull/1224) counted repeats of named openings. [#1753](https://github.com/DenisSergeevitch/whales2human/pull/1753) allowed re-pairing that could break chronology. [#2085](https://github.com/DenisSergeevitch/whales2human/pull/2085) concerned similarities across hydrophones, not sequences of calls. Here we keep chronological order and fix the role labels before linking. We reconstruct **which recorded calls form rounds**, not identities from raw sound. This does not retest W03 or predict a listener's next action. Whole paths and reference cells can use future calls.

* In each REC take the two most frequent local roles, lower number first to break a tie. A round links starts more than 20 ms and at most 1.5 s apart. A step joins two rounds made from immediate successive starts on each track. Both old openings must finish their third click before either next start. See [eligibility](plan.md) for gap and history limits. Neighboring steps can share a round.
* The local count takes all such steps. Greedy takes the nearest remaining partner in order. The whole path maximizes the number of linked **starts**, then minimizes their total absolute lag, then breaks ties by index. Each start gets at most one partner. Pace does not choose links. To find the full sensitivity range, [turns.py](turns.py) keeps the longest chains ending at each link. A step adds its contribution only on a move from `(i−1,j−1)` to `(i,j)`. Track the two extrema separately, including incompatible choices. Prefix count times suffix count gives the number of maximum paths taking that move, zero if the move cannot be on one.
* A span at least 1.10 times as long as before means slower; the reciprocal means faster. Same direction scores +1, opposite −1, otherwise 0 (at least one below threshold). The reference independently cycles each track's changes within REC, prior-span class and return-time class, including identity. Its exact expected signed score is the product of the two local mean signs. It preserves marginal tendencies, not serial dependence, swimming or a shared stimulus. Movable means the product can vary. This is not a probability test.
* For each group sum retained scores minus their references. Divide by **all locally eligible steps**, even when a path drops some. Average groups equally. Thus the unit is excess signed agreement per original opportunity, not a fraction of whales. Unretained steps contribute zero. Require a worst-path mean of at least +0.05 plus positive group omissions and controls. No model fitting.

## Planned result: fail

[Full scores, exclusion counts and omissions](scores.txt). The main panel met support: 86 steps (40 required), four groups with at least three, 33 movable on the canonical path (20 required). At the planned 1.5 s limit all 144 admissible links in later S01 coexist. Every later step was forced in both native tables (86/86 S01, 87/87 S19A). The local count, the greedy alignment and every maximum alignment gave the same score within each table. These panels cannot tell us which method works better when partners are ambiguous. The near-copy veto removed no later links.

| View | Local steps | Whole: same / opposite / neutral | Expected signed sum, pooled | Local mean | Whole mean | All maximum paths, means |
|---|---:|---:|---:|---:|---:|---:|
| S01 earlier | 254 | 8 / 2 / 243 | 2.473068 | +0.089016 | +0.089277 | +0.088447 to +0.089537 |
| S01 boundary | 42 | 1 / 0 / 41 | 0.125874 | +0.020813 | +0.020813 | +0.020813 |
| S01 later | 86 | 1 / 0 / 85 | 0.456664 | +0.002299 | +0.002299 | +0.002299 |
| S19A later | 87 | 1 / 1 / 85 | 0.305495 | −0.004456 | −0.004456 | −0.004456 |

The earlier mean falls to +0.013799 without the two-step 119a group. Later, 115b has only two steps and the weakest S01 group contrast. Omitting 133b+134a leaves −0.001727. Only two-role excerpts give +0.001300; ignoring the two history classes gives +0.001648. The threshold, omission and reannotation conditions fail. Most steps do not involve two large changes. These scores neither rule out smaller changes nor measure whether the other whale answered.

### What sets the sign?

[Review by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/2093#pullrequestreview-6478944908) prompted this breakdown of the existing scores. **Forced** means a step is in every maximum alignment. **Movable** means that rotating the changes can alter the product at that step, not that another partner is available.

For each group divide the observed signed sum (same minus opposite) and the reference sum by that group's local step count, then average each column equally across groups. The pooled reference above is not the quantity subtracted from the observed mean.

| Later S01 | Observed mean | Reference mean | Excess |
|---|---:|---:|---:|
| Original five groups | +0.006250 | +0.003951 | +0.002299 |
| Omit 133b+134a | 0 | +0.001727 | −0.001727 |
| Split sw100b003 (post hoc), all five groups | −0.001442 | +0.001844 | −0.003286 |

The two negative scores have different explanations. In [the original panel](scores.txt), the only joint acceleration contributes `(1/32)/5`. Omit its group and every remaining step is neutral: the negative excess comes entirely from subtracting the reference. In [the split panel](challenge.txt), 100b goes from 23 to 26 steps, including one opposing change. The two nonzero observations cancel in the pooled count, but their groups have different sizes: `(1/32 − 1/26)/5` is already negative before the reference is subtracted.

## What could overturn the sign? Retrospective checks only

1. [Matching](challenge.md). On later S01, even keeping only positive contributions yields at most **+0.006835** at fixed references and denominators. This bounds every subset, not different measurements or a new normalization. Dropping one link can nevertheless turn +0.002299 negative (minimum −0.003951). At every distinct timing window from 1.5 through 3 s (33 checks per view including endpoints), realign from scratch. The first non-forced step appears at 2.0893 s. At 3 s, 93 S01 steps are forced, nine optional and two excluded. Across windows S01 extrema span +0.002188 to +0.008918. S19A spans −0.004567 to +0.001922. Window choice can change its sign, but no single tested width admits both signs by changing maximum paths alone.
2. [Sections](sections.md). Of 84 common later steps all have identical gaps and signed scores. Two local keys disappear and three enter. The S19A minus S01 difference of −0.006755 consists of −0.005769 from entries, −0.001063 from changed reference values on common steps, +0.000077 from reweighting, zero from departures and changed observations. Zeroing the opposing step's contribution without renormalizing leaves +0.001314. Give S01 just the two S19A boundaries described above: **+0.002299 → −0.003286**. Remove them in S19A: **−0.004456 → +0.001130**. Holding even the single-role reference pools at their native values gives −0.005133 and +0.001236 after the respective edits. Reselection and the resulting change in support suffice. [Traces and arithmetic](challenge.txt).
3. [Every combination of cuts](envelope.md) after inter-onset gaps longer than eight seconds, without joining native sections. On S01 the score spans −0.006210 to +0.003767; all 512 S19A partitions give negative scores. After seeing the counts, we [checked the opposing step](pivot.md). In **all 1,792 negative S01 partitions** that step enters; in **all 256 positive partitions** it does not. Of eleven possible cuts, only three ever flip the sign when all other cuts are held fixed, all in `sw100b003` (after CSV rows 3091, 3111 and 3119). [Exact counts](verify.txt). These are combinatorial alternatives, not independent samples or equally likely annotation errors. Cutting at every eligible gap gives −0.001818 and −0.002987. A gap between annotations is not evidence of silence.

**Practical consequence.** Define the two tracks independently of arbitrary file boundaries before testing a paired rhythm. Splitting at every gap beyond the horizon makes the selection invariant to *further pre-splitting at those same gaps*; it does not identify a whale. Test the behavior on new continuously covered encounters with separately localized callers, multiple possible partners, pre-call movement and enough simultaneous changes. Do not tune this panel further.

## Inputs

[Manifest](inputs.tsv), accessed 23 December 2026. External data only. Fieldwork and original annotations: Shane Gero and the Dominica Sperm Whale Project. S01: [Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, 2024](https://doi.org/10.1038/s41467-024-47221-8), Project CETI dialogues, revision `7228c8e`; the [Zenodo copy](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. S19A: [Assayag, Gero, Paradise & Diamant, 2026](https://doi.org/10.1080/09524622.2026.2684665), retagged deployment table `aab40e2`; [source ledger](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/SOURCES.md#s19a-retagged-deployment) notes conflicting code licenses and no separate data license. Link only. See manifest for full revisions and SHA-256. Use REC, Whale, TsTo, click count and first two intervals. No audio or source tables included.

Use one deployment per date, all recorded excerpts in that deployment. Early: 2014 Apr 16/24/29 (106a,114b,119a), 2015 Mar 2/19/26 (061b,078a,085a). Boundary: Mar 31 (090a). Later: 2015 Apr 1/7/10 (091b,097a,100b), 2016 Apr 24 (115b), May 12/13 (133b+134a together). Exclude all other tags, including simultaneous ones, and extra S19A date 103a. S19A reuses encounters, not independent confirmation. Animals may recur. Excerpt boundaries and assignment can use information beyond the openings.

## Reproduce

Python 3.12.16 standard library, Bash, curl and diff. From the repository root (or extracted archive), set `D` to an external directory with both verified CSVs, or download them as below. Do not run optimized Python.

```bash
set -eo pipefail
cd experiments/whole-turns
D="$(mktemp -d)"
while IFS="$(printf '\t')" read -r sha name url; do
  curl --proto '=https' -fsSL --retry 2 "$url" -o "$D/$name"
done < inputs.tsv
python -I -m unittest discover -s .
python -I turns.py "$D" | diff -u scores.txt -
python -I challenge.py "$D" | diff -u challenge.txt -
python -I verify.py "$D" | diff -u verify.txt -
```

Expect 26 tests and three empty diffs. [verify.py](verify.py) uses separate rational CSV parsing, direct donor products, a suffix grid and explicit enumeration of maximum paths. It compares step keys within tracks, controls, greedy and whole counts, exact extrema and path-use counts; it separately enumerates the cut distribution. The tests also compare all 512 possible 3×3 link graphs with brute force. These are checks of the calculation, not new observations.
