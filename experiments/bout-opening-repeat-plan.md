# T02 · Does repeating an opening predict the wearer's next marked start?

2026-12-22 · @SeiOkami with OpenAI Codex · exploratory on reused recordings.

## Question

When a marked nonwearer role A repeats its own recent opening in an ongoing
calling episode, is the tag wearer B more likely to supply the next marked
start? A repeat could accompany a handover. The shared-activity rival is that
similar rhythms cluster inside episodes, and B's own recent calling and prior
turn order already explain when it takes a turn.

[#258](../theories/failed/opener-invites.md) tested a first call after 10 s with
no marked starts. [#1317](../theories/failed/unanswered.md) found a similar
stopping contrast in reverse, consistent with shared session boundaries.
[#1297](../theories/failed/join-opening-match.md) compared A's gap with B's.
The cue here compares two openings of A. Published outcomes and the source
structure were known when this plan was written. No new outcomes were scored.

## Opportunities and outcomes

- Use S19A tag, exact REC and released Bout as a single episode view. A is a
  nonwearer Whale label local to that view. B is the singly credited Focal
  wearer with a consistent IDN in that deployment. Score one opportunity per A.
- At the third marked arrival from A plus 100 ms, compare both positive gaps
  with the same gaps in A's latest earlier marked opening in the episode. That
  opening's third click must precede A's start. Both ratios must lie in
  [0.8, 1.25] inclusive for a repeat. Require two earlier B starts in the
  preceding 60 s within the episode and B's last marked end before A's start.
- Abstain for a new marked start at or before issue after A starts, unresolved
  histories, dual-wearer credits and competing prefix clicks within 2 ms. Use
  #1317's equal-count, gap-vector 2 ms same-date screen for dual credit.
- A unique next start in the same episode in (issue, issue + 4 s] scores 1
  if B and 0 for a reliably marked nonwearer role. A missing, tied, disputed or
  unassigned next start is unknown. Report opportunities and every exclusion.
  No anechoic path, hearing or continuous annotation is assumed.

## Comparison and decision

- Fit equal-date-weight ridge logistic models with penalty 1 on standardized
  slopes and an unpenalized intercept. Hold out dates, keeping all views of a
  date together. The baseline has A's current and previous log gaps, time since
  its prior start, B's recency and last period, absolute error to B's expected
  start from that period, owner/other counts over 10 and 30 s, prior mark's role
  relative to A and B, A's run length, episode rank and age. Use log1p for
  nonnegative time and count predictors. Do not use the eventual episode length.
- Add the repeat indicator, expecting a positive slope and lower equal-date
  Brier. Require three dates with both cue levels and outcomes, positive gain
  after removing the largest date and gain exceeding both adjacent one-step
  rotations inside tag/REC/Bout/A on the movable scored subset. Rotate across
  all issued opportunities before restricting to known outcomes.
- Show date scores, 95% resampled date interval of fixed score contrasts and
  unknown outcomes by cue. A nonpositive gain retires the forecast conditional
  on these marks. Weak support or failure of the date/placebo checks is
  inconclusive. Recount historical features and verify outcome masking before
  scoring. Also report a conservative source sensitivity excluding near-IPI
  pairs (medians within 0.10 ms); missing pulse evidence is unresolved.

## Inputs and replay

Use the ledger's SHA-256 pinned [S19A retagged](../SOURCES.md#s19a-retagged-deployment)
and [S01 tables](../SOURCES.md#s01-dominica-dialogues). S01 historical supplies
dates by modal exact coda-ID join, S01 dialogues splits sw061b00 by exact
tag/onset. All dates and simultaneous views are reused. Repeated wearers can
link dates. No table redistribution. Verify with Python 3.11+ and NumPy:
`python -I experiments/bout_opening_repeat.py RETAG HISTORICAL DIALOGUES`.
