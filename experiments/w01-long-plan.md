# Plan · Does the W01 ending cue survive where it could fail?

Status: **frozen before scoring any long-coda outcome.** Owner @Serouce. Parent
[W01](../discoveries/closing.md). Related, not duplicated: [#93](https://github.com/DenisSergeevitch/whales2human/pull/93)
(structural ceiling on ≤11-click codas), [#154](https://github.com/DenisSergeevitch/whales2human/pull/154)
(threshold / start-click / allowance sweep, keeps trivial cases), [#46](https://github.com/DenisSergeevitch/whales2human/pull/46)
(W01 within clans).

## The question

[W01](../discoveries/closing.md) forecasts "at most two more clicks" once a rapid
sequence slows past 100 ms from click nine onward. [#93](https://github.com/DenisSergeevitch/whales2human/pull/93)
showed this forecast is **guaranteed to hit on every coda of ≤11 clicks**: the
trigger fires at click k ≥ 9, so a coda of length ≤ 11 has ≤ 2 clicks left no
matter what its gaps do. The launch Pacific matched result (123/129 vs 105.17
expected) therefore mixes genuine forecasts with trivial counting successes.

**Does the slowdown still beat matched peers on codas long enough that the
forecast could actually fail?** If yes, the ending cue is more than a counting
ceiling. If the advantage disappears once trivial cases are removed, the Pacific
result is largely structural.

## Fixed design (decided before looking at long-coda outcomes)

| Setting | Choice |
| --- | --- |
| Acoustic distinction | Unchanged W01: first eight gaps each ≥ 15 ms, first two ≤ 230 ms, median opening pace 30–60 ms; first gap ≥ 100 ms ending at click k ≥ 9. No threshold, pace branch or allowance is changed. |
| Prediction time | At click k closing that first ≥ 100 ms gap. Only gaps up to k are used to issue the forecast. |
| Caller | The producing whale. S02 carries no individual identity. |
| Recipient | **None.** This is a caller-association timing test, not a listener test. No hearing, intention or meaning is inferred. |
| Behavior / horizon | Number of further annotated clicks after k; forecast ≤ 2. |
| Unit of comparison | One coda. Group by recording date. Matched peers are same-date. |
| Expected direction | O − E > 0 if a genuine slowing cue; ≈ 0 if a counting/ceiling artifact. |
| Strongest rival | Annotation boundary convention and coda-length mix; the ceiling itself. |

### Eligibility and abstention

- **Primary restricted set:** S02 codas with `nClicks ≥ 12` that pass the unchanged
  W01 opening. A length-12 coda firing at k = 9 can still run 3 more clicks and
  miss, so this set contains real failure opportunities, unlike the ≤ 11 set.
- **Abstain** when no gap from click nine onward reaches 100 ms (no forecast).
- **Primary peer pool:** also restricted to `nClicks ≥ 12` on the same date, so
  peers could fail too. Matching is the launch rule unchanged: at the same click
  number k, up to three peers that had not yet crossed 100 ms by k, elapsed time
  within 100 ms and opening pace within 10 ms, ranked by elapsed difference plus
  four times pace difference; expectation = mean peer fraction ending within two.
- **Reference rows (not new scoring):** the launch full Pacific matched result and
  the complementary ≤ 11-click (trivial) subset, to show where any advantage lives.
- **Descriptive secondary (labelled outcome-dependent):** among restricted
  forecasts, those with `len − k ≥ 3` (a miss was possible at the trigger). This
  selects on length-after-trigger and is reported only as description, never as a
  decision gate.

### Score, comparison, split

- Primary score: matched O/n vs expected E (sum of peer fractions), and the
  equal-weight-per-date fraction. Also raw hits/issued and the remaining-click
  histogram [0,1,2,3+].
- Comparison: launch full Pacific (123/129 vs 105.17) and the trivial ≤ 11 subset.
- Split: by recording date. The rule is frozen, so nothing is fit. **Every S02
  date was already used by the launch W01 Pacific result, so this is an exploratory
  reanalysis of the same recordings, not a biological replication.**
- Dominica development (S01) is scored with the same restriction as a second
  collection, reported separately, never pooled with Pacific.

### Frozen decision gates

Let D = O − E on the primary restricted matched set, and a = O/n − E/n.

- **Not merely a ceiling** if D ≥ 5 **and** a ≥ 0.10 **and** D stays > 0 after
  removing the single largest date **and** more dates are up than down.
- **Ceiling-driven** if D ≤ 0, or a < 0.05 after the trivial cases are removed.
- **Inconclusive** otherwise (including fewer than 30 matched forecasts or fewer
  than 4 dates with matched forecasts — underpowered).

These gates are fixed now. No gate is relaxed after scoring. A failed or
inconclusive outcome is reported as such.

## Data already examined

Before freezing this plan I inspected only **structure**: S02 column names, the
SHA-256 (matches the ledger), and the count of W01-eligible codas by length
(354 eligible; 96 with ≥ 12 clicks; 258 with ≤ 11). I did **not** score any
long-coda hit/miss, trigger position or matched expectation before writing this
plan. The launch full-sample numbers quoted above are published values, not new
scoring.

## Verification plan

- `experiments/w01_long.py` reimplements the restriction on top of the documented
  rule and prints eligible / abstain / issued / matched / expected, the date
  breakdown, leave-largest-date-out, and the frozen verdict. It checks S02's
  SHA-256 and reproduces the launch full Pacific row as a guard.
- `experiments/w01_long_check.py` is a **second implementation** (its own parser,
  opening, trigger and matching; it does not import `w01_long.py` or `closing.py`)
  that must agree on every published count and expectation.
- Inputs stay outside the checkout. Only derived aggregate counts and the analysis
  scripts are committed. No source rows are republished.

## Addendum after the primary score (no gate change)

The restricted Pacific long pool scored **inconclusive (underpowered: 22 matched
< 30)** under the frozen gates. That verdict is kept. To locate where the launch
Pacific advantage lives, a **descriptive** decomposition was then added: keep the
full launch peer pool and split the matched advantage by the forecast's length
class (≤11 vs ≥12). This is an arithmetic partition of the published launch row
(105+18=123 observed; 105+24=129 matched; 89.83+15.33=105.17 expected), not a new
prediction and not a decision gate. No threshold, allowance, matching tolerance or
gate was changed after scoring. The outcome-dependent `len − k ≥ 3` subset remains
descriptive only.

A descriptive robustness package (`w01_long_robust.py`) was then added: date
bootstrap 95% intervals (10,000 resamples, seed 184), the full leave-one-date-out
distribution, a 36-setting matching-tolerance sensitivity grid, a peer-composition
diagnostic, and explicit ceiling-algebra assertions (also added to the independent
check). These quantify uncertainty and test rivals; they introduce **no new gate**
and change no threshold, allowance or matching tolerance used by the frozen
primary verdict, which remains `inconclusive (underpowered)` for Pacific long.

The same descriptive decomposition was then extended to a third collection,
[S05](../SOURCES.md#s05-birth-encounter) (the automatically annotated July 2023
birth encounter), to test whether the ceiling confound is general or
collection-specific. The unchanged rule reproduces the launch birth row (79/84,
matched 72/76 vs 42.17). This is the same question on another collection, not a new
gate; the birth long-coda decomposition is long +28.83 vs trivial +1.00. S05 is
one encounter, so no date-level bootstrap is reported for it.

## Review correction (2026-12-21)

The maintainer asked to drop the inference that the slowdown truncated long
continuations, to describe the 25 `len − k ≥ 3` cases as misses, and to limit
the Caribbean and Pacific summaries to the observed decompositions. Selecting
≥3 clicks left selects exactly the ≤2-rule misses, so 0/25 is guaranteed by
construction. The restricted Pacific estimate remains inconclusive. Annotation
effects and a regional difference stay open. Frozen gates and scores are
unchanged.
