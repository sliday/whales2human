# Paired interruption implementation note

2026-12-22 · frozen before running the scorer

This note fixes implementation details of the [first plan](paired-interruption-plan.md).
The SHA-256 pin covers the input bytes. Rows from other tags are outside
the sample. Parse finite decimal fields, using the literal Focal values
1.0 and 0.0; invalid Focal values are unknown. Stop each click vector
at the first missing or nonpositive gap and read no more than the 40
available gap fields. Store times in seconds. Use a 1 ns comparison
allowance for floating-point inclusive timing limits where subsecond
gap and beat differences are computed.

- Run both tag orientations separately on each date. For the coarse
  offset use nearest-integer rounding with ties to even, then use the
  actual time difference of each retained anchor. Sort a deployment by
  onset and row number. Keep backward anchors ordered by their onset
  on the focal clock. A mutual unique match requires exactly one
  candidate in each direction at the same local offset. Test this
  identity also at offsets ±5 ms. A companion B prefix must be Focal 0.
- The earliest marked row after B3 is the potential entrant. Never
  skip an earlier row to find a later plausible cue. The entry
  window includes 5 and 25 ms before the projected beat. If both
  views qualify, start with the focal view's candidate. The same A
  row pair must account for both near observations. Focal must
  distinguish the two labels within each REC, and their nonblank
  local Whale labels must also differ. In the IPI medians use
  finite positive values less than 65535. The clear-view check
  includes the ±30 ms edges and considers all stored marks of
  local rows other than B. A row of another view or excerpt
  cannot supply local coverage.
- For an incomplete row that starts between 2 s before the
  projection and the right response-window edge, an unknown or
  sufficiently long Duration is unresolved. To score either member of
  a case or control, require a row starting strictly after the projected
  beat and at most 30 s later in both excerpts. Treat a B4 within the
  selected interval as unresolved when it coincides within 2 ms with
  any other local row's stored mark. Require the stated B4 IPI
  screen for a clear-only recovery. The directional comparison
  excludes unresolved cases and controls entirely.
- Count preceding activity in the 3 s before B's onset, including
  the left edge and excluding the onset, on the focal view;
  use 0, 1, or at least 2 rows with a different local role.
  Use this same focal-view measure for both cue orientations and
  the control. A control is an otherwise eligible linked B with
  no near cue and neither view showing a competing mark within
  30 ms. Do not impute an A row for the control. Process cases by
  focal onset within each date and focal tag. For a contrast,
  code absence as 1 and on-time mark as 0. Subtract
  close-minus-clear control from close-minus-clear case, then take
  date means and weight available dates equally. A date with no
  matched pairs provides no contrast. Seconds and row IDs are
  relative to the input package.
