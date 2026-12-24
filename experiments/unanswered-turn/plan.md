# Plan · Does a whale turn more when its own coda goes unanswered?

Owner: @aklto. Plan, scorer and report written by Claude (Opus 5.5) through Claude Code.
This plan is committed before any heading outcome has been computed. **Exploratory**: all
four dates below have been used here before for other listener questions (see "Data already
examined").

## Stage and check

Stage 4, **Listener**, check **found** (currently 0 of 4). The check passes if the rule
below shows a listener pattern beyond the named rival, meeting every criterion under
"Pass rule". Anything else leaves the bar where it is.

## Question and reason for the cue

In a coda exchange, the wearer of tag B (the **listener**) makes a coda. Either another voice
starts a coda soon after (answered) or nobody does (the exchange breaks off at B). If codas
help companions keep contact, a whale whose call goes unanswered has lost track of the others
and should reorient to search or rejoin, as contact-calling animals do after an unanswered call.
The listener here is listening for the *absence* of a reply. T-1317
([failed](../../theories/failed/unanswered.md)) tested the same cue against a **vocal** outcome
(stops calling) and failed. No test has used it against the listener's **movement**.

- **Acoustic distinction (cue):** `unanswered` = no non-wearer coda (S19A `Focal` 0 on B's own
  tag) *starts* between the start of B's coda and 3.0 s after its end. `answered` otherwise.
- **Prediction time `t`:** end of B's coda + 3.0 s.
- **Caller / recipient:** the caller of the coda is B itself (credited `Focal` 1 on B's tag);
  the recipient whose behavior is forecast is also B, responding to whether others answered.
  The co-tagged whale A gives the "caller state" and shared-situation covariates.
- **Behavior and horizon (outcome):** B's absolute heading change from its own tag over
  `(t, t+30 s]`: angle between the circular mean heading in `[t, t+2 s]` and in
  `[t+28 s, t+30 s]`, in degrees (0 to 180).
- **Unit:** one B wearer coda (a prediction moment). Episodes (below) are the resampling unit.
- **Expected direction:** unanswered → **larger** heading change (positive coefficient).

## Who qualifies and when to abstain

Pairs with tag clocks tied by shared codas: 119a/119b (2014-04-29), 078a/078c (2015-03-19),
090a/090b (2015-03-31), 091a/091b (2015-04-01). Each tag of a pair serves in turn as B, with
the other as A. Offsets are re-estimated by the scorer from codas with identical inter-click
intervals on both tags and compared to the published values (119 −1870.161 s, 078 −2466.838 s,
090 −1449.715 s, 091 −2000.202 s); if they differ by more than 1 s the scorer stops.

A B coda is used only if all of these hold (all known at `t`):

1. It is credited to B (`Focal` 1) and is **not** also credited to A as A's own coda on A's
   tag (identical intervals within 2 ms and onset within 2 s on the pair clock): a coda
   credited to both wearers has no known caller.
2. **Ongoing exchange:** at least one non-wearer coda started on B's tag in the 60 s before B's
   coda began. (So `unanswered` means the exchange broke off, not that B called alone.)
3. **Coverage:** B is at ≥ 5 m depth at the start of its coda and at `t` (tags list ~5% of
   codas above 0.5 m, ~95% from 5 m, per #1487/T-1502), so an absent reply is not a deaf tag.
4. Both tags have pressure and heading over `[t−60 s, t+30 s]`, and `t+30 s` lies inside both
   tags' annotated span (first to last S19A row of that tag).
5. Heading is defined: |pitch| ≤ 70° in both outcome endpoint windows and both prior-turn
   endpoint windows.

## Rival (strongest competing explanation)

**Shared activity state:** whales socialising near the surface both call and answer densely and
roll and turn a lot; whales starting to travel or dive call sparsely and turn little. So the
answer rate and turning could share a cause with no response by B. The rival model therefore
contains, at `t` (all computed from data available at `t`):

- B's own recent turning: heading change over `[t−30, t]` (same definition as the outcome).
- B's depth, vertical speed (depth change over the last 10 s), mean |roll| and mean |pitch| over
  the last 10 s, and activity (mean dynamic acceleration magnitude, `|A − 1 s running mean|`,
  over the last 10 s, a speed / stroking proxy).
- B's calling: its own codas starting in the last 60 s.
- Bout activity heard: non-wearer codas starting on B's tag in the last 60 s.
- Caller state / co-tagged whale A: depth, vertical speed, heading change over `[t−30, t]`, own
  codas (A `Focal` 1 on A's tag) in the last 60 s, and |depth A − depth B|.
- Time of day: sine and cosine of local clock hour at `t` (S19A `TagOnTime` + seconds).
- Date fixed effects (in-sample model only).

## Score and comparison

1. **Forward effect `F`:** ordinary least squares of the outcome on the rival covariates plus
   the `unanswered` indicator; `F` = its coefficient in degrees.
2. **Placebo `P` (has the response already started?):** the same regression with the outcome
   replaced by B's heading change over the 30 s ending at the **start** of its coda, and the
   prior-turn covariate replaced by the heading change over the 30 s before that. A real
   response to a missing answer cannot appear before the coda. `D = F − P`.
3. **Uncertainty:** episodes = moments of one pair joined when consecutive moments (on either
   tag, pair clock) are ≤ 120 s apart, so one exchange heard on both tags is one unit.
   Bootstrap over episodes, stratified by date, 2,000 resamples, seed 20261222; percentile 95%
   intervals for `F` and `D`. Also: `F` per date, and leaving out each date.
4. **Held-out check:** leave one date out; fit the rival with and without the cue on the other
   three dates (no date effects), predict the held-out date; compare mean squared error.

## Pass rule (found)

All of: (a) `F > 0` with its 95% interval above 0; (b) `D` 95% interval above 0; (c) adding
the cue lowers pooled held-out squared error; (d) `F > 0` on at least 3 of the 4 dates
(dates with ≥ 5 unanswered moments). If (a)–(d) all hold with the opposite sign, I report a
pattern opposite to the prediction, say the directional prediction failed, and do **not**
claim the check. Any failure of (a)–(d) → **not supported**; the bar does not move.

Planned sensitivities (do not change the verdict): answer window 2 s and 5 s; outcome horizon
15 s and 60 s; depth gate 10 m; dropping B codas that are the last annotated row of their
recording file (`REC`); answers counted only when the answering coda is also listed on A's
tag (on the pair clock) as A's own coda — caller = the co-tagged whale.

## Data

- [S19A](../../SOURCES.md) retagged DSWP coda table (`dswp-2014-2016-retagged-maor-2025.csv`,
  SHA-256 `17b37605…7460c`, checked by the scorer against `experiments/inputs.sha256`).
- [S06](../../SOURCES.md) Dominica DTAG prh files (10 Hz pressure, pitch, roll, heading,
  acceleration) for sw14_119a/b, sw15_078a/c, sw15_090a/b, sw15_091a/b, checked the same way.
- Source data stay in `~/whales-data`, outside the repository.

## Data already examined

All four dates have been used for many listener tests (turns, depth, dives, overlaps; e.g.
T-79, T-688, T-1272, T-1317, #1493). I have seen cue counts in T-1317 (unanswered within 10 s
is ~17% of wearer codas in exchanges, all tags), never this cue against heading. Splitting is
by date only; there are no unused dates with two clock-aligned tags.

## Closest open PRs and how this differs

- #1493 (boris-timofeenko): silent listener's swimming effort after a call breaks a silence —
  undecided (p = .20). Cue there is another voice *starting*; here the cue is no reply to the
  listener's *own* coda, outcome heading.
- #79 (HiGal): another whale's coda neither led nor followed the wearer's next turn — cue is a
  heard coda, timing of turns. Here: absence of reply to own coda, size of turn.
- #1272 / #1474 (svetamorag): overlapping companion codas → listener movement (65 tests
  failed) and a signed-bearing overlap-turn audit. Cue is overlap, not a missing reply.
- #208 (ifgolubev): identified listener holds back after identified call — vocal outcome.
- Merged T-1317 (unanswered → stops calling): same cue, vocal outcome, failed. T-688
  (incoming call → smaller turn): heard-call cue, failed.

## What would make it fail

Any of (a)–(d) failing. In particular a placebo effect as large as the forward one would say
the unanswered codas come in moments that were already turning more (state, not response).
