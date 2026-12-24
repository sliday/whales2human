# Synthetic rehearsal of a family of listener forecasts

23 December 2026 · @eugeneasib with OpenAI Codex

Follow [#1649](blinded-pilot.md) and [the discussion in #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8005862609).
The existing rehearsal protects one unseen batch. This addition asks how
to count several frozen forecasts together without losing the refusals,
negative results and unsupported tests. Retain one prediction per disjoint
batch. No data requested or reserved. All examples are invented.

- Freeze a family before exposure. Use one fixed sample of independent
  encounter groups per test. One win means a strictly better encounter
  score than the frozen rival. Ties, abstentions and lost coverage cannot
  score a win. If fewer than 80% of the planned groups have coverage,
  return no score. This is one example rule, not a requirement for others.
- Test P(win) ≤ 1/2 by an exact upper binomial tail on the full planned n.
  Apply Holm at family level .05, carrying each unavailable test at 1.
  Show raw and adjusted values and keep the reason for every unscored row.
  Reject incomplete, repeated, changed or unexpected records. Check a
  case in which dropping a no-score would change the verdict.
- Plan for the first Holm threshold .05/m, m = 1, 3 and 100. Report the
  first n reaching .80 power under independent wins with probability .70,
  and also n+1. These planning examples were checked separately with SciPy
  before this commit. No preregistered biological claim.
- At m=3 and n=55, enumerate coverage and wins exactly under 100% and
  80% independent coverage. Conditional on coverage use .50, .60 and
  .70 per group. Include no-score runs in every denominator. Also evaluate
  54 planned groups as a separate pre-use sensitivity, never as a deletion
  after observing results. These are scenario probabilities, not estimates
  for a real archive. Validate against direct enumeration on tiny examples.
- Require stable plan references, unambiguous groups in a private inventory,
  no prior exposure and a fixed decision table before a steward proceeds.
  Failed, inconclusive or unscored attempts must stay visible. A new
  threshold or changed scoring code requires a fresh batch.
