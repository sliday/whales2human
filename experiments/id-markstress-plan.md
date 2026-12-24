# Sensitivity of #2221 to equally supported query anchors

The preceding markambiguity audit reported 64 ambiguous crops and
33 ambiguous chronological queries. #2203 moved cuts by fixed offsets.
Here use all actual co-optimal detector sets without choosing among
them by labels. Preserve current training anchors and PCM components.

- Rebuild all 40 query variables for each distinct optimal set.
  Fit each original chronological #2221 verifier on the original
  features once. Reselect the leading two from its gallery for each
  query variant. Apply unchanged pairwise models trained on each
  pair's full earlier history, plus the shared-date control in the
  natural panel. Check every original prediction and score against
  the two published decision tables before drawing conclusions.
- For all 144 natural queries report changes in the first choice,
  selected pair, direct winner, .80 issuance, replacement at .80 and
  agreement-gated .80 decision. Record per-query score extremes.
  Repeat on the #2221 omitted-name diagnostics separately. No forced
  probability threshold for pairwise selection beyond the original
  0.5 tie rule. Treat a first-stage ranking tie as a replay failure.
- Compare original outcomes with unanimous issued decisions (otherwise
  abstain) and filtering to single detection sets. Count hits, known
  errors, unavailable-label errors and abstentions on all queries.
  Also report per-query possible and guaranteed hits and errors over
  the sets, a diagnostic envelope only. Show days, IDs, dropped dates
  and natural versus masked cases separately. No deployment claim.
