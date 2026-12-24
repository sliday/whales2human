# Does acoustic timing distinguish the proposed short links?

Post hoc stress test of fourjoin (1959820eb). Already known are 14
agreements, including seven 5722 with unique crop lengths. #1011
checked a proposed locator against sampled decoys. #1395 required
at least five clicks. Here every mono clip competes against the whole
four-click catalogue **without** filtering on duration.

- Reproduce the existing fourjoin decisions, unchanged. Compare a
  length-only rule that requires exactly one row of any count within
  one sample, and that row must have four clicks.
- Independently count fully aligned patterns over all 818 valid
  four-click rows at each of all 362 clips. Keep the #1011 frozen
  detector and grid (500 ±5 ms, 0.25 ms steps, ±1% scales including
  unity, four distinct hits within 2 ms). Require a unique four-hit
  winner. As a stricter diagnostic count those also ≥2 hits ahead of
  every other four-click pattern. This search knows only the starting
  anchor and that the desired series has four clicks. Longer series
  are intentional negative queries, not competitors in this arm.
- Run the same acoustic searches at 470 and 530 ms separately, including
  the full duration-gated fourjoin procedure. Also remove the proposed
  locator at the original anchor before competition for every method.
  Keep the original outside-duration screen fixed. Reject duplicate
  claims globally per method and condition. Show counts before and
  after that veto, since it can conceal false alternatives.
- Score against the proposed #1011 file rows only after blind candidates
  are frozen. Count locator conflicts including those on longer files.
  For the seven 5722 show the number of alternative full matches and
  their distinct IDN, same-name alternatives and nearby three-hit
  matches. Distinguish added coverage, lost coverage and apparent
  confidence under displacement or removal. Controls are dependent,
  the locator itself uses duration and order, and neither a link nor
  an IDN is biological ground truth. No training.
