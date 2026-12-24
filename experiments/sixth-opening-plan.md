# T02 · Will the wearer reach six clicks?

@dKosarevsky with Codex. Exploratory S01 reuse. Saw W03 pairs, T-11,
other PR titles and CSV header/first row before planning. Unlike #11
we predict annotated continuation, including endings, without selecting
on a future gap. No new encounters.

Use the seven T-11 single development tags, one per date. At local
role 1 B's fourth click select the latest other-role A onset in the
preceding second in the same REC. Abstain if absent or A2 has not
arrived strictly before B4. Exclude invalid prefixes. Predict six or
more clicks on that B row. Faster A openings should raise the chance.
The rival is B's own developing rhythm and relative entry time.

Leave one date out. Average binary labels of 15 nearest training
examples (ties by CSV line), Euclidean distance on B's three log gaps
and age of A in seconds, each standardized on training rows. Add
0.10 for A gap below 150 ms, subtract 0.10 otherwise, clip to [0,1].
Compare equal-date mean Brier loss with baseline and with the same
adjustment using the preceding eligible A cue cyclically within REC
in B4 order. Require 0.005 gain over both and positive gains deleting
any one scored date. Nonpositive vs either fails, smaller gains
inconclusive. Require at least four scored dates and both classes in
every training fold or call insufficient. Report per-date losses,
leave-one-score-out range, all adverse cases, and check eligibility
independently. Recheck excluding A1 or A2 within 2 ms of any B prefix
mark. Labels cannot establish hearing, silence or distinct paths.

Run python3 -I experiments/sixth_opening.py FILE on the S01 dialogue CSV
pinned in SOURCES.md. Next seek independent paired tags.

## 2026-12-23 · Attribution correction requested in review

Retain the original runs. Before fitting or rotating, exclude any
scored B row sharing role 1 credit with a different tag on that
development day (same count, at least four clicks, every corresponding
gap differs by strictly less than 2 ms). Scan all alternate tags,
including unscored counterparts. Rebuild both the full and proximity
samples, all training scales, neighbors and within-recording rotations.
No thresholds changed. Reviewer identified lines 2379 and 2547.
