# Does a feeding buzz point to the other whale's next depth?

@Waland2 with OpenAI Codex · 20 December 2026 · [T01](../theories/current/dive-intention.md)

A prey pursuit might mark a profitable depth. If so, after a surprising
burst of fast clicks from A, forecast more movement by B in the direction
of that layer. Both whales could instead be following dive cycles and
shared prey. The comparison gets **both whales’ motion** before adding
the acoustic distinction.

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/100)
weighted two possible donors in 2005. [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
tested strokes in 2017. Here there is one designated A per B and the
target is signed vertical displacement. [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
led me to these same 2019 experiments for a different question (later
buzz occurrence). Read those PRs, the paper and field definitions,
checked the schema, clocks and mask totals. No paired outcomes or
behavior values inspected. No launch data. This is a new exploratory
prediction on independent dates relative to #100.

## Freeze before looking

- [Wensveen et al. 2025](https://doi.org/10.1016/j.marpolbul.2025.117742),
  [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904),
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Use experiment 1 (241a/b), 3 (244a/245a), 8 (255b/c), 9 (259a/b)
  in both directions, by Table 1, never by synchrony. Exclude failed
  pressure 255d, unpaired, redeployed or unanalysed tags. Check first
  UTC bins against tag-on. No inferred states or location data.
- Predict B’s depth change in metres from the first sample at t to
  t + 60 s, positive down. A’s cue is BUZZ_pres (one or more marked
  terminal buzz starts versus explicit zero) in the minute ending
  60 to <120 seconds before t. No inference of silence. Use the
  mean of A’s start and end depths as its layer, not the exact depth
  of a click. Both B at t and A’s layer must be ≥100 m down, with
  ≥50 m separation for a distinct direction. No gate on B's future
  behavior. Report all exclusions, directions and errors.
- Require consecutive 60 s records in fitBool_baseline from five
  minutes before each anchor (B at t, A at cue start) through B's
  endpoint and A's cue end respectively. Require finite inputs and
  outcome. No carry across breaks. Tag-wearer source assignments
  come from the study. Timing buffer allows for transit but cannot
  demonstrate a direct path, proximity or reception.
- Hold out each complete experiment across midnight. Fit on eligible
  rows of the other three only. Use linear ridge (sum of squares +
  30 times sum of squared slopes, training population standardization,
  free intercept, equal rows). H sees B’s depth, five preceding minute
  changes, last absolute change, three-minute change, prior strokes
  and buzz flag and their five-minute means, previous DW_2h, UPAS_2h
  and TS. C adds the same history for A, its cue-minute depth change
  and strokes, signed layer difference, absolute difference and sign.
  Compare also repeating B's last change.
- Predict A’s buzz flag from C’s inputs by the same ridge clipped to
  [0,1]. F = C + 5 m × sign(layer − B depth) × (flag − prediction).
  Five metres is a tenth of the minimum layer separation. Score mean
  squared error (MSE) within B, then average equally across directions
  and experiments. Derive the maximum possible saving over C for any
  common nonnegative multiplier by quadratic minimization, a hindsight
  bound only. Also score reversed sign and adding 5 m toward A regardless
  of sound.

## Try to break it

- Rotate A’s unsigned residual series (flag minus prediction) within
  each direction and continuous joint control stretch, retaining the
  direction to the layer at each forecast. Draw independent uniform
  cyclic offsets including zero, 1,999 draws, seed 241. Compare observed
  saving to rotations with add-one upper tail. Keep fits fixed.
  Report group deletions with refitting and individual losses.
- Rescore when B was not already moving toward that layer in its
  last minute. Check the first baseline run only, shift A’s cue one
  bin earlier and later with full reselection and refitting, and
  exclude cases where B also has a buzz in a bin overlapping A’s.
  These are diagnostics. No tuning to recover a lost forecast.
- Need ≥3 experiments with both directions, ≥60 cases and ≥10 in
  each acoustic class per experiment. Below this, inconclusive.
  With support, retire if equal-experiment saving over C is ≤0 or
  ≥2 supported experiments lose. Candidate only for ≥1% lower MSE
  than C, positive in every supported experiment and all guards,
  beating H, persistence, reverse and unconditional, rotation tail
  ≤.05. Otherwise inconclusive. Score all eligible groups.
- Commit code before transfer. Check synthetic clocks and injected
  direction, then run once. Independently reconstruct cases and
  scores from source rows. Replay from root with
  `python3 -I experiments/buzz_layer.py "$D/Supplementary_data.Rdata" --details`
  (rdata, NumPy). Use new synchronized audio and prey observations
  for any next prediction.

## Decisions after the first run

- [Frozen scorer](https://github.com/Waland2/whales2human/commit/6f03b0ee775c781c3b84eb5494adfe641a1dea48).
  Simulated clocks, a control break, future-value changes and a 5 m
  injection passed (recovered 4.992 m on the artificial outcomes).
  The first archive run stopped in the earlier-bin diagnostic. After
  the shorter tag ended, subtracting one from the last available
  index could reuse an old minute. [Shift the time before looking up
  the index](https://github.com/Waland2/whales2human/commit/1d55e1363fa3d62d282cdb3762b22a50436f7309).
  Tested unequal lengths before inspecting scores. All 39 lines from
  the interrupted run matched the replay, including the primary,
  rotations, deletions and subsets. No primary change. All dates used.
- F lost to C (1328.552 vs 1323.686 m²), even though there were more
  individual wins than losses. H beat both. To understand this
  **after scoring**, separate marked from zero minutes, compare raw
  movement toward the layer before and after the forecast, and
  decompose the original saving. Check the bound allowing different
  weights by experiment and compare the identical correction on H.
  Check influence of individual minutes. These descriptions cannot
  change the decision. No further weight or lag selection.
- Also checked the order of events using B's displacement from
  four to three minutes before prediction, and clock consistency
  with incidental test-sonar flags. Both are post hoc. A second
  implementation independently matched the 1,737 forecasts and
  the refit scores. The full account, including the two positive
  subsets, is in the [failed prediction](../theories/failed/buzz-depth-target.md).
