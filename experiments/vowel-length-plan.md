# Plan: does the spectral class of a coda set its length?

Written and committed before any comparison below was scored. Exploratory, on reused recordings.

## Claims under test

[Beguš et al. 2026](https://doi.org/10.1098/rspb.2025.2994) call codas with one spectral peak `a` and with two peaks `i`. We read the [preprint, version 1](https://doi.org/10.1101/2025.06.09.658556), in full. The journal version was closed to us. On 628 `1+1+3` codas of four tagged whales the authors report:

1. `i` codas are 0.13 s shorter than `a` codas (t = −6.84), read as a length that belongs to the vowel.
2. `i` codas come in two lengths in three of the four whales and in the pooled data (Hartigan's dip test), read as a contrast between short and long `i`. They conclude that durations are "intentionally controlled".
3. Whales differ in their baseline length, compared to speaking rate.

The model has a term for the whale and none for the day, the bout or the depth. The dip test treats every coda as an independent draw. Codas come in runs of similar calls, so both choices could matter.

**Closest results.** [T-345](../theories/current/ship-noise-vowel-audit.md) showed that `a` is common at depth and `i` near the surface within `1+1+3`. [T-1339](../theories/current/pressure-tempo.md) found no clear link between call length and depth. [T-597](../theories/current/coarticulation-depth-audit.md) audited the carry-over claim of the same paper. None tests the three claims above. All recordings here were used before.

**What separates the explanations.** If the class sets the length, `a` and `i` codas in the same bout differ by about 0.13 s. If the setting does (day, depth, tempo of the bout), the difference shrinks towards zero inside a bout. If a whale has a short and a long `i` to choose from, both can turn up in one bout. If tempo drifts from bout to bout, each bout has one length.

## Seen before this plan

The published tables. Our rerun of them: 628 codas, −0.1318 s, t = −6.84, per-whale slopes −0.154, −0.146, −0.101, −0.126, and all eight dip values of Table 3 to two decimals. Counts of codas by whale, tag, bout and label, without lengths. No length was compared within a bout, day or depth.

## Data

[S58B](../SOURCES.md#s58b-spectral-labels) `codamd.csv` (label, type, length) and `codasp.csv` (automatic label), joined by coda number to [S19A](../SOURCES.md#s19a-retagged-deployment) (tag, start). Depth from [S06](../SOURCES.md#s06-depth-and-posture) `p` at floor(fs × start). Scope is the authors' own: focal `1+1+3` codas with a manual label from ATWOOD, FORK, PINCHY and TBB.

A **bout** is the authors' own: it ends when the wearer's next coda of any type starts 10 s or more after the last click. That gives 98 bouts, 25 of them with both labels (227 codas; FORK 12, PINCHY 8, ATWOOD 3, TBB 2), and 34 changes of label between neighbours.

## Test 1 (primary): `a` against `i` inside a bout

Least squares of length on label with one level per bout. Null: rotate the labels inside each bout, independently, 20,000 draws, two-sided. Rotation keeps runs. Interval: leave one bout out, t with 24 degrees of freedom.

- **Survives** if p < .05 and the interval lies below zero. Add "smaller" if the interval excludes −0.132.
- **Not seen at the published size** if p ≥ .05 and the interval excludes −0.132.
- **Inconclusive** otherwise.

Planned checks, none of which changes the verdict: neighbours only, in both orders. Bouts of 60 s. Without each whale. Codas whose manual and automatic labels agree. Without codas credited to two wearers (same date, same click count, all gaps within 2 ms on two tags). All whales.

We also refit the published model after rotating labels over each tag's whole day, 2,000 draws, to see how often runs alone give |t| > 2 or 6.84. And we refit it on codas above 20 m only.

## Test 2: two lengths of `i`

For each whale we keep its number of `i` codas in each bout and simulate a whale with **one** length: bout means from a single-peaked distribution, normal spread inside a bout, both sizes fitted to that whale's `i` codas. Two shapes for the bout means, normal and uniform. 5,000 draws each. The calibrated p is the share with a dip at least as large as observed. Serial dependence inside a bout is left out, which favours the published claim.

- A whale's two lengths **hold** if the calibrated p is below .05 with both shapes. The paper reports ATWOOD, FORK and TBB. The controls below show that TBB, with 15 `i` codas in three bouts, cannot be judged this way, so the verdict rests on ATWOOD and FORK.
- **Not shown** for a whale otherwise. That is not proof of a single length.

Then we ask where the lengths change. Split each whale's `i` codas in two by least squares (2-means). Count neighbours in a bout that fall on different sides, against 20,000 shuffles over all `i` codas of that whale. Report how many bouts with at least two `i` hold both lengths, and the split by day. Descriptive.

## Test 3: baseline by whale

ATWOOD and PINCHY each have one tag day, so whale and day cannot be separated for them. For FORK (three days) and TBB (three days) we list the mean length by day beside the spread between whales. Descriptive.

## Controls, run before the score

- **Test 1.** Made-up lengths on the real bouts and labels, with bout means, spread and lag-one correlation taken from all codas together, ignoring labels. Planted differences of 0, −0.05 and −0.132 s, plus a world with no difference and a tempo that wanders. 400 draws each. The false alarm rate should be near 5% and −0.132 found in at least 80%.
- **Test 2.** How often the ordinary dip test calls one clustered length two. How often the calibrated test finds two real lengths if the whale picks one for each coda, or one for each bout.

If the controls fail, the affected test is reported as uninformative.

**Outcome of the controls, before the score.**

| Made-up lengths | Result |
| --- | --- |
| Test 1, no difference | p < .05 in 4.5% of 400 draws |
| Test 1, no difference, wandering tempo | 7.5% |
| Test 1, −0.05 s | found in 91.8% |
| Test 1, −0.132 s | found in 100% |

| Test 2 | ATWOOD | FORK | PINCHY | TBB |
| --- | ---: | ---: | ---: | ---: |
| One length called two by the ordinary dip test, normal / uniform bouts | 0 / 0% | 6 / 17% | 0 / 1% | 54 / 56% |
| Two real lengths found, one picked per coda | 95% | 58% | 48% | 2% |
| Two real lengths found, one picked per bout | 66% | 31% | 28% | 2% |

Test 1 is ready. Test 2 can speak for ATWOOD, weakly for FORK, and not for TBB. We changed its rule accordingly, before scoring. The made-up lengths for test 2 use each whale's own spread and its 2-means centres, so the shape of the `i` lengths was used here, as in the published figure.

## Second program

Written separately, with its own reader, regression and dip algorithm. Main numbers must agree to three decimals, p within simulation error.

## Limits known now

Four whales, eight tag days, one clan. Labels come from one team's listening and inspection. A label can depend on depth or on the receiver, so a difference tied to the label need not be a choice by the whale. Length is measured from click times, not from spectra, so labels and lengths are not measured from the same quantity.
