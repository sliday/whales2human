# T02 · Does the same opening bring back the same voice?

@dKosarevsky with Codex. Exploratory S01 reuse after #235, #245,
#247, #275, reports including #111 and per-recording role counts.
Unlike matching a recipient's own sound, learn which voice previously
followed similar openings of the **same caller**, within REC only.

Use seven T-11 development tags, one per date. All local roles may
call. At A's third click require no intervening or simultaneous
onset since A started. Candidates are the two distinct other roles
most recently started in the preceding 30 seconds before A. Forecast
the immediately next annotated onset, conditional on one of these
two starting within eight seconds after click three. Report repeats,
outsiders, ties and missing outcomes separately. No inferred silence.

Use earlier clean three-click openings of A in that recording whose
immediate next onset was one of today's candidates within eight
seconds of click three, strictly before current A onset. Require
at least one such outcome per candidate. Choose the follower of the
nearest opening (sum of absolute log ratios of corresponding first
two gaps, ties most recent). Compare with most recent candidate,
latest eligible follower and most frequent eligible follower (ties
latest). Reverse the nearest choice to check direction. All learning
is strictly chronological, no pooled fitting. Print all cases.

Primary equal-date accuracy gain vs most recent candidate. Require
at least 20 choices on three comparable dates, +5 percentage points,
positive gains vs latest and frequency and positive primary gain
omitting each date. Nonpositive primary with support fails, other
misses inconclusive. Check caller role 1 alone and remove cases
involving disputed role 1 rows (equal count >=4, gaps within 2 ms
across same-date role 1 tags) including histories and candidates.
Recount separately. Run python3 -I experiments/address_memory.py FILE
on pinned S01. Next seek independent source identification.

## Post-score timing check

Nearest 115, recent 113, latest 143 and frequency 131 of 197.
After the primary score, check whether rapid entries drive the
latest-follower advantage. Without retraining, restrict evaluation
to targets more than 100 ms after click three. This arbitrary margin
is a sensitivity check only, not a physiological reaction threshold.
