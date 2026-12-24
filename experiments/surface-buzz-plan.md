# Which of two minutes had a buzz before a departure?

@Waland2 with OpenAI Codex · 20 December 2026 · exploratory extension of
[T01](../theories/current/dive-intention.md)

If a feeding opportunity draws another whale down, a more recent
terminal burst of rapid clicks from A should raise the chance B
leaves the surface. Compare **01 with 10** in two completed minutes on A.
Both have exactly one minute with a marked buzz start. Recovery after
B's last dive and shared dive or prey cycles could explain both.
These clicks indicate attempted feeding. They differ from social codas.

I read the project, open work, papers, fields, clock ranges and mask
totals. No behavior values or forecasts examined for this question.
These are used encounters. [#95](https://github.com/DenisSergeevitch/whales2human/pull/95)
and [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
target subsequent feeding, [#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
and [#179](https://github.com/DenisSergeevitch/whales2human/pull/179)
require B at depth. Here B must still be shallow. No launch holdouts.

## Sample and clocks

- Train on [Isojunno 2020, S148M](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b),
  `Manuscript_mtab_etab.Rd` SHA-256
  `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  Use Start_UTC as in [#148](https://github.com/DenisSergeevitch/whales2human/pull/148).
  Fix one A per B in 2005 (199a → b, b → c, c → a). Use both directions
  on 182a/b and 186a/b in 2017 up to the first pass on July 1 at 22:18
  and July 6 at 04:12 UTC respectively ([S101T, Table 3.8](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf)).
- Reserve four whole experiments from [Wensveen et al. 2025, S160W](https://doi.org/10.1016/j.marpolbul.2025.117742),
  [revision 0a36e4c](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
  `Supplementary_data.Rdata` SHA-256
  `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Use datetime and fitBool_baseline on both sides. By Table 1 take
  1 (241a/b), 3 (244a/245a), 8 (255b/c) and 9 (259a/b) both ways,
  keeping overnight records together. No failed pressure 255d or
  [double deployments](https://github.com/DenisSergeevitch/whales2human/pull/164).
- At B's first depth at minute t predict **depth ≥30 m at t + 60 s**.
  Require ≤10 m at t and t − 60 s, deepening by ≤2 m over that minute.
  This screens gross departures but can miss a turn. A's two minutes
  end 60 to <120 s before t. Use nBUZZ > 0 or BUZZ_pres = 1 versus
  explicit zero. Use field identities and published wearer annotations.
  A buffer allows for transit. Reception, exact turn time, path and
  proximity are unknown. A zero need not mean silence.
- Require continuous valid histories from ten minutes back for B
  and five back from the two-minute endpoint for A, depths through
  each anchor, prior stroke counts and buzz flags, and B's next depth.
  Count exclusions in sequence. Fit on all eligible training minutes
  including 00 and 11. At test abstain on ties. Count each B minute
  once. Show spell, event, wearer and experiment counts.

## Competing predictions

Use logistic regression on training rows only. Standardize by training
population SD (omit constants), sum negative log likelihood plus 10
times half the sum of squared slopes, intercept free.

- H uses B's depth, change over one minute, consecutive samples ≤10 m
  counting back through t − 10 min, that count capped at six as a
  second feature, maximum depth in that history, previous stroke count,
  mean strokes and fraction of buzz minutes over ten minutes.
- C adds A's endpoint depth, last two separate minute changes, net
  five-minute change, last two minutes' mean strokes, fraction of buzz
  minutes over the preceding three and **sum of the two flags**.
- F doubles the odds for 01 relative to 10 at equal C by multiplying
  C odds by √2 or its reciprocal respectively. Compare reversed order
  and a constant increase. Score mean squared probability error (Brier),
  averaging minutes within experiment, then experiments equally. Show
  losses by order and check whether *any* positive symmetric log-odds
  adjustment helps under log loss (convex derivative at zero).
- Rotate order labels cyclically within each B shallow spell, fixed C
  and outcomes, 1,999 draws with NumPy default_rng seed 312, including
  zero offsets. Report movable cases and add-one upper tail of saving.
  Show leave-one-experiment and leave-one-spell effects. Test no prior
  deepening, B shallow at all minute samples back through t − 4 min,
  and A clock ±20 s with reselection. In experiment 8 compare with
  simultaneous 254a (different experiment) where both donors qualify,
  keeping the same B forecast times. No assumption of acoustic isolation.
- Require ≥80 forecasts, ≥10 departures and ≥3 experiments each with
  both orders and a departure. Below this, inconclusive. With support,
  retire if F fails to lower overall error vs C or loses on two or more
  experiments. Candidate only if saving ≥.001, ahead of all comparators,
  positive in every group, all omissions, movement and clock checks,
  beating the alternate donor where comparable, rotation tail ≤.05.
  Otherwise inconclusive. No tuning after transfer.

Commit the scorer before transfer, test with artificial histories,
then score once. Rebuild the main comparison independently from source
records. Print locators, order, probabilities, outcome and errors for
every test case. From the root, with both originals outside the tree

```sh
python3 -I experiments/surface_buzz.py "$D"
python3 -I experiments/surface_buzz.py "$D" --transfer --details
```

Record development decisions and failures here. A future test needs
independent encounters with received audio and posture through departure.

## Development decisions before the 2019 test

[Plan e9fd1e6](https://github.com/Waland2/whales2human/commit/e9fd1e6fa8e40565f36b6995f228220c99651266)
and [scorer edd66ed](https://github.com/Waland2/whales2human/commit/edd66ed3a8afd0b6b2179a836cbed611c1566439).
Synthetic histories checked missing data, the minute boundary, depth gates,
clock shifts, odds and spells. Training on 839 minutes gave 28 departures.
In sample, the order rule raised error from .046476 to .047232 on 164
forecasts (7 departures). Only the 2005 group improved. Keep the rule.

Add three challenges to diagnose this result, with no change to the
decision. First, 164 forecasts used 112 positive minutes. Greedily
retain the earliest scored window on each B then skip any overlapping
two-minute window on A. Second, there were no departures in the first
five shallow samples. Compare with the departure rate at each exact
shallow count in training (cap 11, add half a hit and half a miss).
Third, [Wensveen et al.](https://doi.org/10.1016/j.marpolbul.2025.117742)
flag unreliable surface stroke rates. Refit C without B stroke features.
For the different donor check also substitute only 254a's order, keeping
the original C. Use the 1-based positions in the released tables.

## After transfer

[Scorer 1c9fb00](https://github.com/Waland2/whales2human/commit/1c9fb00b79c6529ab4bf5c3a6878ad48b4e7ff6a)
froze those checks. On development data the disjoint comparison rose
from .035409 to .035683 on 102 cases. Dropping B strokes gave .054275
to .054326. Age alone gave .055120. Transfer then gave .132939 to
.146036 on 170 cases (13 departures). Retire the forecast.

Inspecting misses showed one positive minute on 259b supplied both
forecasts in experiment 9. A minute used twice can only have a departure
on its second use. Counting the same positive twice accounts for six
older-window departures. To audit this selection, report first uses only,
pooled minute scores, the effect of removing experiment 9 and when an
isolated 01 could have supplied a second forecast. Keep both original
scores. These are post hoc diagnostics on spent data.
