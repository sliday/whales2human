# Which way does the ending change?

T02 · @Nafarion with OpenAI Codex · [#2028](https://github.com/DenisSergeevitch/whales2human/pull/2028)
· 2026-12-23 · **exploratory, no reliable gain**
· [Initial commit disclosing earlier scores](https://github.com/Nafarion/whales2human/blob/d8d3630e002df9fc74b27ffd9a80df86bfaaf660/experiments/choice-of-ending/plan.md)
· [Detailed rules and follow-ups](../../experiments/choice-of-ending/plan.md)

**A tempting 24/30 reduces to two wins out of six disagreements.**
Suppose the wearer usually ends with a short gap and the other role
ends evenly. Even if the wearer changes to even, that might already
be its most likely alternative. Give two forecasts the same chance
of a change. Does steering that change toward the other ending help?

We tested this after [#1853](../current/intervening-call.md) on
the same 16 Dominica dates. The two analyses below use exactly the
same starts. They share one outcome and cannot replicate each other.

## The comparison that removes the change rate

At click three of D, predict stop now or a future ending with a
short, middle or long final gap relative to preceding gaps (cutoffs
.8 and 1.25). STOP3 keeps an already heard final gap out of the
future classes. The ratio for longer trains still depends partly on
the opening. P is the latest own train, A the latest other train,
both completed at least .1 s before D starts. Keep starts without A.
The baseline uses the two heard gaps, P, own history and timing
including other activity and A availability. It lacks A's shape.

A conflict requires P to agree with the baseline's most likely
continuation M, and A to differ. Multiply the probability of A's
ending by 1.5 and renormalize continuations only. A generic
correction keeps exactly this new probability for M and the same
STOP3 probability, dividing the remaining mass by the baseline
odds. Both corrections know a conflict exists. Only their division
of the alternatives differs. Without a conflict both use baseline.

| Panel | D | A available | Conflicts | M / A / third / stop | Baseline | Generic | Directed | Shifts beaten |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| Early, 7 dates | 787 | 458 | 133 | 118 / 13 / 2 / 0 | .488802 | .489291 | .488615 | 965/999 |
| Later, 7 dates | 178 | 104 | 40 | 34 / 5 / 1 / 0 | .789734 | .789898 | .787951 | 829/999 |
| May 2018, 2 dates | 161 | 82 | 32 | 22 / 6 / 3 / 1 | .542946 | .540363 | .540659 | 478/999 |

Log loss in nats per start, lower is better, dates equally weighted.
Early training only, excluding test day, adjacent days and known test
wearers. The 975-shift cutoff was chosen **after seeing results**.
All panels miss it. Ties within 1e−12 (0, 46, 3) do not count.
The gain reverses in May. Removing individual test dates or named
wearers preserves a positive gain in the first two panels, but
12 starts on 2015-04-07 supply .001559 of Later's .001947. Without
that date it falls to .000453. In May the single-date gains range
from −.002196 to +.001604. Anonymous marks preclude identity checks.

**Could this be persistence?** Replace A by the next other start
within 30 s on rows with both. Give ineligible starts the baseline.
The first three gains use all D. The last two reweight dates after
restricting to rows with both candidates. Each gain compares directed
with generic using the indicated candidate, in nats per start.

| Panel | Past | Past if both | Future if both | Both, n | Restricted past | Restricted future |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | +.000676 | +.000568 | −.000563 | 351 | +.001283 | −.001200 |
| Later | +.001947 | +.001947 | +.001959 | 86 | +.003850 | +.003872 |
| May | −.000296 | −.000697 | −.000804 | 60 | −.005327 | −.000734 |

Later alone looks almost identical backward and forward. The future
comparison cannot be used for prediction.

### Why so few examples distinguish the rules?

Of 205 conflicts, 174 keep M and one stops. The corrections assign
identical probabilities to those 175 outcomes. Only 15, 6 and 9
starts distinguish direction, with 13, 6 and 8 remaining if their
P/A through D spans cannot overlap. No panel has ten disjoint
cases on each of five dates. The post hoc ceiling of 40% on one
date is just met in Early (6/15 on 2015-03-02) and broken in Later
(3/6 on 2015-04-01) and May (5/9 on 2018-05-20). Only 2/21 informative
S19A other marks have a same-date gap match on another tag under
the #1853 screen (0/15 Early, 2/6 Later). All nine May marks are
anonymous. A pooled role need not represent one animal.

* **Post hoc, conditional on seeing a change**, copy A versus pick
  the more likely of the two alternatives under baseline. Copying
  gets 24/30, baseline 26/30. They agree in 24 cases, both right
  in 22. Copying wins two of the remaining six. These are hard
  choices after removing M and stop, **not** prospective accuracies.
  Directed and generic pick different four-class winners only
  once in 205 conflicts. Relative to baseline they change the
  winner eight and seven times respectively.
* Rotate other labels within their own segment. In only 8/15, 0/6
  and 6/9 informative cases can A become the third class. Keeping
  the entire conflict mask reduces that to 3/15, 0/6 and 0/9.
  Only 1, 0 and 3 cases even have an already completed other example
  of that alternative within the history window.
* Convolve exact segment distributions. With unrestricted shifts
  .0511 of the mass gets at least 24 hits, but the number of trials
  changes. Among draws with trials, .2048 reaches a hit fraction
  of 24/30 or higher. With the fixed mask the fraction is .4375 and
  **every** allowed shift has 5/6 later and 6/9 in May. This is
  limited variation, not a calibrated test of the absence of copying.

## Does the longer history help at any earlier click?

Fit new models at D's start, click two and click three, with history
frozen at the start. The outcome, eligible D and folds stay fixed.
G uses timing, history availability and the opening heard so far.
H adds up to three own shapes. A adds the latest other shape to H.
L also adds the average of up to two earlier other shapes.
Here units are **bits of log loss per start**, with positive H−L
favouring the other history. No information capacity is inferred.

| Panel and click | G | H | A | L | H−A | H−L | L vs H shifts beaten |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early 1 | 1.192 | .755 | .782 | .822 | −.027 | −.067 | 81/999 |
| Later 1 | 2.026 | 1.409 | 1.347 | 1.370 | +.062 | +.038 | 872/999 |
| May 1 | .851 | .700 | .680 | .684 | +.020 | +.015 | 979/999 |
| Early 2 | .926 | .626 | .661 | .695 | −.035 | −.069 | 90/999 |
| Later 2 | 1.913 | 1.191 | 1.162 | 1.198 | +.028 | −.007 | 879/999 |
| May 2 | .744 | .594 | .588 | .587 | +.006 | +.007 | 994/999 |
| Early 3 | .916 | .618 | .656 | .686 | −.038 | −.068 | 117/999 |
| Later 3 | 1.840 | .965 | .957 | .975 | +.008 | −.010 | 859/999 |
| May 3 | 1.510 | .738 | .756 | .759 | −.017 | −.021 | 777/999 |

The first own example already lowers onset loss from G to .791,
1.396 and .676. More own examples help consistently only on early
dates. In May even hearing a second interval can **worsen** fitted
forecasts. Small panels and overconfident extrapolations matter.
The latest other shape alone helps at Later onset (+.062), but
costs .027 in Early. The longer history loses to A at onset in all
three panels. No clock clears the post hoc yardsticks of ≥.05 bits
and >983 shifts for H−L in all panels. With three
other examples available there are 331, 74 and 65 starts (114, 31,
21 greedily disjoint spans). The early lead still favours H.

In a post hoc component check first documented publicly in ca07f8e42,
one tempting interaction of own persistence and agreement with the
other history lowers later onset loss from 1.370 to 1.203. Adding
the agreement fraction alone gets 1.229. The full model loses in
May (.692 vs .684). On those same later dates a plain 75% repeat
of P mixed with 25% smoothed training frequencies gets **.832**.
This undercuts a claim that the gain demands an interaction.

## Try to disprove the apparent direction

The inherited loader skips roles above two, potentially joining
unrelated windows. Restoring them as breaks following
[#1909](https://github.com/DenisSergeevitch/whales2human/pull/1909)
removes 107 early and later starts and alters history on 87 more.
May uses unchanged starts, yet its gain over generic flips from
−.000296 to +.000333 through training alone. The May baseline itself
worsens from .542946 to .648800 nats, dwarfing the contrast.

Two other readings of the original text matter. Keeping the penalty
but averaging instead of summing the weighted training loss gives
118/33/26 conflicts and +.002220 in May, at much worse baseline
loss (1.273634). Counting starts and runs since the last reset
instead of within 30 s gives 136/41/32 and −.000171 in May. The
original fit uses summed loss and 30 s counts. Neither reading
establishes direction.

Screening near-identical
click times (≤1 ms) among roles 1 and 2 gives −.000506 in May.
An independent implementation screened collisions **before** dropping
extra roles. Keeping that variant gives +.000079. The two readings
retain 680 vs 655 early, 125 later and 159 May starts. Reversing
roles gives positive gains throughout but pools potentially different
animals. In the alternate labelled tag view even the early sign flips.

**New branch test.** With third-role breaks, refit L on each of
999 circular shifts of other descriptors in training **and** test.
Reuse each displaced call consistently across folds and prefixes.
Numbers below are observed H−L, median shifted H−L [central 95%]
and strict wins. These are perturbation ranges, not confidence intervals.

| Click | Early | Later | May |
| --- | --- | --- | --- |
| 1 | −.067 vs −.080 [−.135, −.035], 708 | +.0501 vs +.014 [−.079, +.097], 794 | +.014 vs −.020 [−.068, +.009], 986 |
| 2 | −.071 vs −.086 [−.141, −.039], 731 | −.015 vs −.036 [−.142, +.063], 650 | +.006 vs −.018 [−.073, +.008], 953 |
| 3 | −.073 vs −.088 [−.142, −.036], 708 | −.022 vs −.049 [−.156, +.029], 732 | −.032 vs −.077 [−.162, −.006], 874 |

Even the strongest shift result (May at onset) buys only .014 bits.
The later onset gain just clears .05 but lies inside the shifted
range. All three early estimates favour the model without the
other shapes. The joint threshold fails.

Only past features enter actual forecasts. Completed labels, overlap
screens, clock boundaries, three-click eligibility and quality are
given retrospectively. Roles are local, with pooled others. Even the
wearer label can be disputed. No attachment, direct path, recipient
or arrival is independently verified. Circular shifts can import
future descriptors. In particular own shifts can even substitute D,
so use them only as destructive diagnostics. There is no inference
of intention, imitation or a message. A decisive test needs disjoint
new dates with independently sourced calls, known arrival and many
cases where the two candidate alternatives actually differ.

## Replay

From repository root with Bash. Tested with Python 3.12, NumPy 2.3.5, SciPy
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
E=experiments/choice-of-ending
for name in cases score choices history ablate review refit
do
  python3 -I "$E/$name.py" "$D" "$PWD"
done
```

The shared [input reader](../../experiments/fourth-return/run.py)
and [role screen](../../experiments/intervening-call/run.py) check
the SHA-256 pins. Expect 109 disputed rows, the start and conflict
counts above, and 30 alternatives in choices. History clocks 0/1/2
mean clicks 1/2/3. Columns are G, P, H, A, L, interaction and P+A.
See the [plan](../../experiments/choice-of-ending/plan.md) for all
feature sets. Refit is the long check. Append `--quick` to its
command for observed scores alone. The second Codex reconstruction
used a separate CSV and worksheet reader, Newton solver and integer
enumeration. It reproduced the main counts, choices, all nine
directional log losses within .000001 and the nine history comparisons.
The [independent review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2028#pullrequestreview-6476789807)
reproduced the main comparisons and prompted the sensitivity
checks and explicit replay rules above.

Gero and DSWP field and annotation work, Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment), Sharma et al.
[S01](../../SOURCES.md#s01-dominica-dialogues), Gubnitsky et al.
[S04](../../SOURCES.md#s04-may-recordings). The shared reader also
loads Project CETI, DSWP and Haifa [S62R](../../SOURCES.md#s62r-remote-codas)
with Mevorach et al. [S120](../../SOURCES.md#s120-dominica-pulse-intervals)
chronology and Aluma et al. [S05](../../SOURCES.md#s05-birth-encounter).
Those anonymous controls contribute no examples. Use only authorized
copies under the original terms linked there. No redistribution
assumed where separate terms are unclear.
