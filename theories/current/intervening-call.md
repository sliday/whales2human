# Which role supplies the ending?

T02 · @Nafarion with OpenAI Codex · [#1853](https://github.com/DenisSergeevitch/whales2human/pull/1853)
· 2026-12-23 · exploratory, inconclusive
· [Plan before scores](https://github.com/Nafarion/whales2human/blob/82c3c3a16a24f9d3258231f466d8f72b861bdcf1/experiments/intervening-call/plan.md)
· [Resolution](https://github.com/Nafarion/whales2human/blob/40dcdf5009fc5a09ac5336a87243893c0947f0af/experiments/intervening-call/plan.md)
· [All rules and follow-up](../../experiments/intervening-call/plan.md)

**The stronger position switches with the incoming role.** Take the
two immediately preceding marked trains B and C. One carries the
wearer label, the other does not. Their endings disagree. When a
wearer-labelled train D starts, which ending will it have?

On early dates the wearer's earlier mark won **61 to 10** when it
came first and **36 to 7** when it came second. Both contrasts keep
their sign on the later dates. But preserving the order within each
role and shifting their alignment often gives a crossover that strong.
We have no reliable extra cue from the intervening train.

An ending is the last gap relative to the mean of preceding gaps,
short below .8, long above 1.25 and middle otherwise. Both previous
trains end at least .1 s before D. Supplied marks, local roles and
disputes are retrospective. Neither rule choosing a fixed position
uses future clicks. Choosing by D's role requires its label. No
independent identity or attachment check is implied. Several animals
can share the other label. No inference about hearing or intent.

## A trap in the motivating comparison

In [#1851](https://github.com/DenisSergeevitch/whales2human/pull/1851)
we chose between A and C in A B C D when A and C differed. Copying B
beat both on the worksheets. That screen favors B even for independent
draws with unequal frequencies. For class probabilities p and a class
X drawn from p, the expected gain over C is Var(p(X))/(1−sum p²).
The selected C is relatively rare. Swap B and C in the filter and
the bias changes sign. This is a possibility proof. Local permutations
preserve more structure than independent draws.

| Quartets | B vs C, all | B vs C, A differs from C | Gain observed vs mean shuffled, percentage points | B vs C, A differs from B |
|---|---:|---:|---:|---:|
| Earlier tags | 854:842 / 1103 | 150:136 / 235 | +6.0 vs +10.1 | 162:165 / 277 |
| Later tags | 187:183 / 262 | 41:31 / 70 | +14.3 vs +12.7 | 43:50 / 90 |
| May single views | 133:125 / 185 | 32:25 / 55 | +12.7 vs +10.1 | 33:31 / 65 |
| May #1851 views | 160:152 / 227 | 36:30 / 66 | +9.1 vs +9.3 | 39:36 / 80 |
| Dated Remote | 109:107 / 163 | 30:24 / 52 | +11.5 vs +13.6 | 27:29 / 57 |
| Undated Remote | 293:303 / 520 | 118:104 / 230 | +6.1 vs +12.0 | 93:116 / 218 |
| Birth | 2020:1953 / 3335 | 713:570 / 1358 | +10.5 vs +10.1 | 620:696 / 1379 |

Reapply the filter after every shuffle within stream. May appears
twice for reconciliation only. May's reversed filter still favors B.
The birth is one event. In the unfiltered first eligible positions
(ends at row 3) B vs C is 84:79 / 111 early and 27:32 / 42 later.
Interior 778:758 / 1003 and 164:155 / 229, last 85:92 / 113 and
29:34 / 39. The first and last can coincide. These are annotation
edges, without evidence of a behavioral stop. See #1805 and #1852
for other questions about order.

## Conflicting endings by role

1 denotes wearer label and 2 pooled other. For each order the
entries give same-role hits / other-role hits / neither. Minimum of
the two net hit rates (divide by all disagreements in that order)
is the test statistic. Shift or shuffle the two class sequences
independently within each stream, preserving role slots and redoing
the disagreement screen. Need to beat at least 975/999 shifts on
each S19A panel. No panel meets it.

| Dates | 121 | 211 | Minimum | Shifts beaten | Central 95% of shifts | Shuffles beaten |
|---|---|---|---:|---:|---:|---:|
| Early | 61/10/2 | 36/7/3 | .630 | 876 | .429–.671 | 999 |
| Later | 17/7/1 | 15/2/2 | .400 | 792 | .039–.519 | 948 |
| May | 13/5/3 | 3/2/0 | .200 | 132 | −.126–.750 | 276 |

Of 1975, 539 and 311 marks respectively, invalid or disputed remove
52, 9 and 0, insufficient history 311, 124 and 51, timing 398, 102
and 60. Remaining 1214, 304, 200 triples include all role orders.
Among 121 and 211 there are 221 and 120, 55 and 40, 37 and 20
opportunities before screening disagreements. Only 54/46, 20/19,
16/5 row-disjoint conflicts by order. Optimistic powers for 65%
decisive wins .680/.555, .245/.297 and .289/.116. No panel passes
the pre-score resolution check. Rotations preserve persistent runs
up to an artificial seam. Shuffling destroys them. Excess over
shuffle alone is compatible with ordinary repetition within roles.

- March 2 supplies 37 and 30 early conflicts. Without it 29/6/1 and
  14/1/1. Removing each date or each known wearer separately leaves
  both signs positive on S19A, including removing IDs in any slot.
  May 20 gives 7/2/2 and 1/2/0. May 23 gives 6/3/1 and 2/0/0.
  Dropping May 23 breaks the rule. No May ID inference.
- Restrict to matching B and C click counts after scoring and the
  May 211 comparison ties 1:1. On S19A both signs persist under
  equal counts, no overlap, alternate tags, omitting blocks with a
  third label or breaking at any cross-tag timing match. The last
  alphabetical view includes sw133b with no wearer. Replacing it by
  sw133a gives 18/6/2 and 15/2/0 later.
- When D has the pooled other label the analogous 212 and 122 give
  50/17/4 and 28/4/0 early, 16/1/0 and 8/2/1 later, 16/4/2 and
  8/0/1 in May. A pooled role need not be a single voice.
- Counterexamples include sw106a rows 3324–3326 in S19A with middle,
  long, short, and sw140b_Coda_25 rows 12,11,13 in time order with
  long, middle, short. Neither previous ending would have worked.

## Can the other role correct a miss?

Post-score check. Freeze the wearer's entire string. Shift only
the other role inside each stream through every offset and convolve
independent stream distributions. Count how many mistakes copying
the wearer could possibly be corrected by choosing the other.
This gives an upper bound before we pay for making a wrong switch.

| Order | Panel | Own correct | Correctable misses | Shift mean | Central 95% | Streams able to change count |
|---|---|---:|---:|---:|---:|---:|
| 121 | Early | 196/221 | 10 | 9.04 | 6–12 | 9/64 |
| 121 | Later | 42/55 | 7 | 5.75 | 4–8 | 4/22 |
| 121 | May | 28/37 | 5 | 4.18 | 2–6 | 2/12 |
| 211 | Early | 103/120 | 7 | 7.53 | 5–10 | 7/61 |
| 211 | Later | 33/40 | 2 | 1.96 | 1–3 | 3/22 |
| 211 | May | 18/20 | 2 | 1.27 | 1–2 | 1/10 |

In 211 the earlier other mark matches D 74 times overall vs 67.13
expected early (upper tail .0172), but 20 vs 21.33 later. Without
March 2 the early upper tail is .118. Shared activity could align
both voices. Restricting to errors and checking dates matters.
A new test needs independently located voices, many more movable
streams and a switch rule available **before** D's ending.

## Replay

From repository root with Bash, Python 3.12, NumPy 2.3.5, SciPy
1.17.0 and xlrd 2.0.2. Keep original sources outside the checkout.

```bash
set -eu
D=$(mktemp -d)
mkdir -p "$D/S04" "$D/Remote"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
tr -d '\r' < experiments/audio-caller-check-files.tsv |
while IFS=$'\t' read -r path id; do
  if [[ $path == S04/*.xls ]] && grep -Fq "  $path" experiments/inputs.sha256; then
    curl -fLsS --retry 2 "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" -o "$D/$path"
  fi
done
tr -d '\r' < experiments/remote-shortage-files.tsv |
while IFS=$'\t' read -r path id; do
  if [[ $path == Remote/*.xls ]]; then
    curl -fLsS --retry 2 "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" -o "$D/$path"
  fi
done
export OPENBLAS_NUM_THREADS=1
curl -fsSL --retry 2 'https://drive.usercontent.google.com/download?id=15y5Yt0IKtH9wzFNWkyzNdDUnhp-a62Kn&export=download&confirm=t' -o "$D/birth.csv"
python3 -I experiments/intervening-call/run.py "$D" support
python3 -I experiments/intervening-call/run.py "$D" score
python3 -I experiments/intervening-call/check.py "$D" --score
python3 -I experiments/intervening-call/exact.py "$D"
```

[Main](../../experiments/intervening-call/run.py) shows N, B hits,
C hits twice (121 then 211), then both rates, followed by the pooled
other and all roles. [Independent reconstruction](../../experiments/intervening-call/check.py)
reports N, disjoint N, B, C and neither. The two Codex implementations
agree on both wearer orders by date and all #1851 worksheet counts.
[Exact checks](../../experiments/intervening-call/exact.py) include
brute-force synthetic examples, within-role repertoire expectations
and phase distributions. The reported intervals are reference ranges
under these perturbations, not population confidence intervals.

Gero and DSWP field recordings, Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Sharma et al.
[S01](../../SOURCES.md#s01-dominica-dialogues) sections, Gubnitsky et al.
[S04](../../SOURCES.md#s04-may-recordings), Project CETI, DSWP and Haifa
[S62R](../../SOURCES.md#s62r-remote-codas), Mevorach et al.
[S120](../../SOURCES.md#s120-dominica-pulse-intervals) date audit and
Aluma et al. [S05](../../SOURCES.md#s05-birth-encounter).

## Follow-up on omitted third-role marks

[T02 follow-up · #1909](https://github.com/DenisSergeevitch/whales2human/pull/1909) · @SeiOkami with Codex · exploratory audit of reused S19A/S01 observations. [Frozen plan](../../experiments/intervening-call/third-role-plan.md) · [full result](../../experiments/intervening-call/third-role-result.md) · [all conflict triples](../../experiments/intervening-call/third-role-triples.csv).

The first replay screened cross-tag wearer disputes only after selecting the #1853 roster. It found zero disputed marks, with early 121/211 conflict counts 75/46 for drop-and-join and 66/41 for the barrier. Its early barrier primary was 0.6818. The [review follow-up](https://github.com/DenisSergeevitch/whales2human/pull/1909#pullrequestreview-6488390722) independently reconstructed that superseded run. Applying the planned screen to all same-date S19A tags finds 109 disputed wearer rows, 53 in the scoring roster, and the early barrier primary becomes 0.6719. The corrected baseline reproduces #1853's early 121/211 conflict counts (73/46) and later counts (25/19), with 876/999 and 792/999 cyclic shifts below the observed primary contrast.

A barrier at omitted Whale 3+ marks changes 14 early conflict triples, raising the early contrast from 0.6304 to 0.6719 and shifts-below from 876 to 984. It changes no later conflict triples; the later contrast stays 0.4000 and shifts-below falls from 792 to 744 because the barrier changes the streams and class sequences used in the cyclic shifts. Retaining 3+ marks as other yields 955/999 early and 839/999 later; dropping whole Tag+REC blocks yields 944/999 and 949/999. The plan's ≥975/999 criterion therefore passes only the early barrier treatment. All order contrasts remain positive, and leaving out any one date does not reverse their signs. A separate implementation reconstructs all treatment counts, scores, changed-triple counts and null summaries.

The early barrier effect is concentrated in 2015-03-02: all 14 changed early conflict triples are from that encounter (67 to 53 combined 121/211 conflicts), and omitting it leaves the barrier and baseline at 0.6389. The 984/999 early phase count is therefore not spread across encounters. This resolves the narrow same-data question: omitted third-role starts can alter early adjacency-sensitive assignments and phase standing. It does not produce the planned two-panel result or identify actual callers, hearing or responses. No discovery or progress stage changed. Reused source rows were not redistributed; see [S19A](../../SOURCES.md#s19a-retagged-deployment) and [S01](../../SOURCES.md#s01-dominica-dialogues) for provenance and terms.
