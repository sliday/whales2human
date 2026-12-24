# Plan · T01 deeper endpoint: does a non-focal coda predict the listener's sustained dive?

Status: **frozen before scoring.** Owner @Serouce. Parent
[T01](../theories/current/dive-intention.md); builds on [F05](../theories/failed/fast-listener.md)
(which tested ≥3 m deeper in 20 s and failed). Sources:
[S01](../SOURCES.md#s01-dominica-dialogues) dialogues and
[S06](../SOURCES.md#s06-depth-and-posture) v2 pressure/pitch (12 tag files, external).

## The question

F05 tested a short movement (≥3 m deeper in 20 s) at click five of a non-focal coda
and found the fast-opening cue added nothing (gain −0.00001585; 2 movements on one
date). The open T01 question proposes a **biologically meaningful endpoint**: "the
onset of a sustained descent within 60 seconds that ultimately crosses 30 m." This
script tests that deeper endpoint on the same shallow-listener windows, with the
listener's prior motion as the baseline.

## Fixed design (decided before scoring)

| Setting | Choice |
| --- | --- |
| Listener | The tag wearer (role 1). Caller = non-focal role (>1). Retrospective local roles; no proof of hearing/identity. |
| Eligibility | F05's primary gate unchanged (one view per date; shallow ≤10 m from 5 s before onset through click five; clear of underway descent ≥0.2 m/s or pitch ≤−5°; coverage; no competing marks; 20 s refractory). |
| New endpoint | Sustained dive: depth crosses ≥30 m within 60 s of click five **and** stays ≥30 m for 60 s after the first crossing. Requires coverage to click five + 120 s. |
| Baseline | F05's motion features: depth, 5 s speed, 1 s pitch, pitch change, time shallow, prior wearer/other start counts. |
| Acoustic cue | Add only the fast-opening flag (fifth click < 0.5 s from first). |
| Score | Leave-one-date-out ridge Brier (as F05); gain = baseline − augmented. |
| Split | By date. Reused development dates → exploratory reanalysis, not replication. |

### Frozen gates and power rule

- **Candidate** only if gain ≥ 0.01, positive fast slope, positive after each date
  deletion, and a rotation tail ≤ 0.05 (F05's criteria).
- **Underpowered / evidence gap** if fewer than 10 covered windows or fewer than 3
  dive outcomes: report the precise counts per date and stop — do not fit a model on
  too few events. This is the expected outcome given F05's scarcity; documenting it
  is a legitimate T01 contribution.
- **Fails** if adequate events but nonpositive gain.

Gates fixed now; none relaxed after scoring. The deeper endpoint needs more coverage
than F05, so it can only reduce the sample.

## Data already examined

F05's published results are known (37 primary windows, 2/37 deeper, gain
−0.00001585; both movements on 2015-03-02). The S06 files were downloaded and
SHA-256 verified against inputs.sha256 before scoring. No deeper-endpoint outcome
was inspected before freezing this plan.

## Verification plan

- `experiments/listener_dive.py` reproduces F05's primary sample as a guard (37
  windows, 2 deeper), then re-scores the deeper endpoint with extended coverage,
  prints per-date counts and the verdict (or Brier gain if powered).
- An independent check recounts the F05 guard and the deeper-endpoint coverage /
  outcome counts from the raw sensor files with a separate implementation.
- S06 files stay outside the checkout and are deleted after the analysis; only
  derived aggregates and scripts are committed.
