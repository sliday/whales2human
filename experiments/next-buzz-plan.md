# Plan: does a feeding buzz's own sound say how soon the same whale buzzes again?

Owner @aklto. Agent: Claude Code (Opus 5.5) chose the question, wrote this
plan before any cue was related to the outcome, and will write the scorer.
Branch `caller-next-buzz`. Exploratory on development data, frozen test on
held-out tags.

## Progress-bar target

Stage 3, **Caller**, check **held** (currently found only). It passes only if
the rule frozen on DSWP 2014–18 lowers the forecast error of the rival model
on the held-out Project CETI 2024 tags by the criteria below. A failure
leaves the bar where it is.

## Question

At the annotated last click of a feeding buzz (a rapid click series during a
possible prey-capture attempt), forecast the wait from that buzz's end to
the start of the **same tag wearer's next listed buzz in the same dive**.
Target: `log(wait in seconds)`. This is the caller's own foraging pace. It
says nothing about a listener, prey capture or communication.

- Caller: the tag wearer, as assigned by the source. Recipient: none (own
  behaviour). Behaviour: next buzz start. Horizon: open within the dive;
  scored only when a next buzz in the same dive is listed (conditional on a
  successor; a final buzz has no target). Unit of comparison: a buzz end;
  errors averaged within tag (whale in DSWP), then equally across tags.
- Expected direction: fixed by development data (see selection rule).
  Literature prior for the leading candidate, ramp-up duration: Zaffina et
  al. (S590Z) separate a slow "Type A" tactic from a fast, long-ramp,
  energetically costly "Type B" pursuit (9.07 vs 1.28 MJ). A costly chase
  could be followed by a longer wait (handling or renewed search), so a
  longer ramp-up should predict a longer wait. Fais et al. (2016,
  Sci. Rep. 6:28562) link longer buzzes with prey chases.

## Data

[S590Z](../SOURCES.md#s590z-dominica-feeding-buzzes), Zaffina et al.
release `8ae26d8`, checksums as in SOURCES.md and `experiments/last_buzz.py`.

- **Development:** `dswp/buzz_events.csv` (DSWP 2014–18, 3,686 buzzes).
  Cue choice and all fitting use these rows only, leave-one-whale-out
  (`individual_id`).
- **Held out:** `ceti2024/buzz_features.csv` (Project CETI 2024, 336
  buzzes, pseudonymous tags `unit_id`). Scored once with the frozen model.
  No identities are matched between collections; repeat animals across
  years cannot be excluded, so this is a later-year test in the same
  population, not a transfer.

Outcome definitions. DSWP: `buzz_start_s` of order k+1 minus `buzz_end_s`
of order k (same whale and dive, exact consecutive order). CETI:
`time_to_next_buzz_s − buzz_duration_s`. A definition check
(`experiments/next_buzz_defcheck.py`, run before this plan, relating no cue
to any outcome) shows CETI `time_to_next_buzz_s` is start-to-start: its
lowest values (8.17, 8.96 s) match DSWP start-to-start (8.65, 9.24 s), not
end-to-start (5.38, 5.57 s), and it never falls below the buzz's duration.

## Features (all known at the current buzz's last click)

Rival model R (required by the lane: depth, vertical speed, elapsed time,
buzzes so far; plus the whale's own previous wait):

- `log_order`: log of order in dive (buzzes so far).
- `depth`: mean depth during the buzz.
- `pre_vz`: vertical velocity before the buzz; `vz`: vertical speed during it.
- `log_elapsed`: log(1 + seconds from the first listed buzz's start in this
  dive to the current buzz's end). In CETI the sum of earlier
  start-to-start intervals plus the current duration; requires every
  earlier order present. (Time from dive start is not in the CETI table;
  DSWP sensitivity adds `buzz_start_s` as dive-elapsed time.)
- `log_prev_wait`: log of the previous wait in the dive; for the first buzz
  set to the training median with indicator `first = 1`.

Candidate cues (the buzz's own sound): `log_ramp` (log ramp-up duration),
`log_dur` (log buzz duration), `rate` (median click rate), `peak` (max click
rate), `ramp_share` (ramp-up / duration).

Not used: post-buzz pause, post-buzz velocity or direction, after-buzz
straightness, `depth_max_dive_m` (whole-dive, future), path to next buzz.

## Model and selection rule

Ridge linear regression of log wait on standardized features, λ = 0.01,
weights equal per whale then per event. On DSWP, leave-one-whale-out:
compute each cue's gain (R MSLE − R+cue MSLE, whale mean). The primary cue
is the candidate with the largest leave-one-whale-out gain **if** that gain
is positive and positive on ≥ 60% of whales; otherwise the primary cue is
`log_ramp` (literature prior). Selection is committed with its dev output
before the CETI score is run. Only that one cue is scored for the verdict.

## Pass rule (held-out, frozen model fitted on all DSWP rows)

**Held** if all four:
1. tag-mean MSLE gain of R+cue over R > 0;
2. tag-bootstrap (10,000, seed 20261222) 95% lower bound of that gain > 0;
3. gain positive on ≥ 60% of scored tags;
4. within-tag permutation of the cue (1,000, frozen model) gives p < 0.05.

**Weakened** if gain > 0 but any of 2–4 fails. **Failed** if gain ≤ 0.
Report the held-out result whatever it is, with per-tag rows, MAE in
seconds, event-weighted gain and a drop-one-tag range.

Abstain (no score) when: no next listed buzz in the same dive; a missing
cue, depth or vertical-speed value; a gap in order before the current buzz
(elapsed and previous wait unknown). All exclusions are counted.

## Strongest competing explanation

Dive phase and patch state: whales buzz faster where prey is dense, and the
buzz's sound may only track depth, phase or how the dive has gone so far.
R holds depth, vertical motion, order, elapsed time and the previous wait;
a cue that only proxies these adds nothing. R cannot exclude unmeasured
prey density or a tag-level tactic preference; the within-tag permutation
checks that the buzz-specific value, not the tag's average, carries the gain.

## Data already examined

- CETI: column names; the first four rows of U001 (printed while reading the
  file header, including four `time_to_next_buzz_s` values); the definition
  check above; and, for T-1176 on branch `caller-last-buzz`, which CETI
  rows are the last of their dive (that study did not use wait times).
  Earlier merged studies used the same CETI rows for other endpoints
  (#590 pause, #622 next duration, #682 depth step, #744 count, #1176).
- No cue has been related to the wait outcome on either collection.

## Closest open PRs (searched open-prs.tsv titles and bodies for "next
buzz", "buzz rate", "buzz", "forag", "S590Z", "caller")

- #1400 (T-1400, Against61): buzz tempo → the post-buzz pause (T-590
  parent), cross-ocean transfer failed, online forecast on Dominica. Its
  outcome is the pause to the next echolocation train, not the next buzz.
- #1176 merged / failed (last buzz of the dive): binary end of foraging,
  not the wait. #622 merged (peak rate → next buzz duration).
- #1596, #1582, #1444, #1010: a buzz and a *companion's* movement; ours is
  the caller's own next buzz.
- #127 / search-time (failed): another whale's pace → B's next buzz wait.
- No open PR forecasts a whale's own wait to its next buzz from its buzz's
  sound.

## Commands

```sh
python3 -I experiments/next_buzz_defcheck.py DIR
python3 -I experiments/next_buzz.py DIR dev
python3 -I experiments/next_buzz.py DIR test
```

DIR holds `buzz_events.csv` and `buzz_features.csv` from the release above.
