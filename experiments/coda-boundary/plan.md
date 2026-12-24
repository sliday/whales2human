# Plan · Is an unexpected change of call type a turn point for the other whale?

2026-12-23 · @danissimov · exploratory, every date already used · frozen before any outcome of this test was read

## The question in plain words

A sperm whale often repeats one call type several times in a row. Sometimes it changes to a type that rarely follows the one before. In birdsong and humpback song such drops in predictability mark the edges of units ([Arnon et al. 2025](https://doi.org/10.1126/science.adq7055)). If the edge of a unit is where a caller hands over, then right after such a change the **other** whale should be the next to call more often than its own rhythm predicts.

**Prediction.** When non-wearer A has just finished a call whose type was unlikely given A's previous call, the tag wearer B makes the next marked start more often than after an expected type. The cue is available at A's last click. Horizon: the next marked start within 5 s.

**Rival explanation.** B's own clock and the activity of the bout already say who is due. A change of type may also sit where voices join or leave, so the shared situation could produce both. The comparison therefore holds B's recent pace, the number of recent starts on both sides and the size of A's call fixed.

**Second comparison.** The same model with a surprise measured **inside** A's call (third gap given the second) in place of the surprise **between** A's calls. A unit edge between calls should help more than a dip inside one.

## Closest results and shared encounters

The closest result is [T-252](../../theories/failed/cross-transition.md): the caller's type did not help predict the **type** of the reply. [T-669](../../theories/failed/turn-memory.md) and [T02 next role](../../theories/failed/next-role.md) tried other cues for the next role and failed, and [T-737](../../theories/current/wearer-join.md) found that the wearer starts more often just after another voice begins, mechanism unknown. All use the Dominica tags of [S19A](../../SOURCES.md#s19a-retagged-deployment) or [S01](../../SOURCES.md#s01-dominica-dialogues), the same 14 dates as here. None used the predictability of the caller's own sequence of types as the cue. The observation that separates the explanations: with B's clock and activity fixed, does the next-role forecast improve when the between-call surprise is added, and by more than under shifts of that surprise within the recording?

## Data

Only the [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns used: `Tag`, `REC`, `Whale`, `Focal`, `IDN`, `TsTo`, `nClicks`, `ICI1`…, `guy_coda_type`. No sound, no movement.

- **Roles.** `Whale` is a label local to a recording. Role 1 with `Focal` = 1 is the tag wearer **B**. Any role above 1 is a non-wearer **A**. The assignment is the source authors'. We do not verify it and we do not know that B heard A.
- **Rows left out at reading.** The 157 rows of `sw133b` with a blank `Focal`, role above 1 and `IDN` = 0. That tag is not used.
- **One tag a date.** Development: `sw106a sw114b sw119a sw061b sw078a sw085a sw090a`. Later: `sw091a sw097a sw100b sw103a sw115b sw133a sw134a`. Both panels are spent: the owner's earlier unpublished tests and many tests in this repository read them. "Later" is a second look with development fits only, never an unseen test.
- **Same wearer.** `sw078a`/`sw085a`, `sw114b`/`sw133a` and `sw091a`/`sw097a` share a wearer ID. When one is scored the other is left out of training.
- **Times.** A call starts at `TsTo` and its clicks follow by the listed intervals, read as microseconds. A call's gaps stop at the first interval that is zero or missing. Everything stays inside one `REC`.

## Who qualifies

For each non-wearer call **a** of role r in a recording:

1. **Complete.** It lists `nClicks` − 1 positive gaps, at least three, each from 15 to 600 ms. (Three gaps are needed for the inside-call comparison.)
2. **Has a predecessor.** The latest earlier start of role r in the recording, **p**, began at most 10 s before a starts. p needs only a type label.
3. **Decision time** t is a's last click. A listener cannot know at t that the call is over. That favors the prediction: if it fails here it fails with a later t too.
4. **B not already calling.** No click of any role-1 call from a's start to t.
5. **Nobody else started.** No other call starts after a's start and up to t.
6. **Recent B.** Role 1 has a start in the 10 s before a's start. If its last two starts are at the same instant the case is dropped.
7. **Target.** The first marked start of any role after t. Dropped if none within 5 s, if it starts within 0.10 s of t (too early to be a reaction), or if two starts tie for first.
8. **Disputed credit.** A role-1 call is disputed if another tag of the same date group (first three digits) holds a role-1 call with the same number of gaps and every gap within 2 ms. Dropped if the last B call or the target is disputed.
9. **Possible tag release.** Flags in recorder seconds, copied from [`dive.py`](../dive.py): `061b` 26830, `078a` 35600, `085a` 34260, `090b` 32485, `106a` 30655, `106b` 32175, `114b` 23390, `119a` 33470, `119b` 31620. Dropped if the last click of a, of the last B call or of the target falls later than 30 s before the flag.

The checks run in this order and each call is counted under the first that removes it. Outcome y = 1 if the target is role 1. A missing mark is never read as silence: every case has a marked next start.

## The two cues

Both use tables learned on the training dates only (development dates other than the scored date and its same-wearer partner).

- **Between calls.** Pairs (type of p, type of a) over every non-wearer call with a labelled predecessor of its role within 10 s, on training dates, leaving out calls past a release flag. P(next | previous) = (count + 0.5) / (count of previous + 0.5 K), K = number of distinct types in the training pairs plus one. The cue is **−log2 P(type of a | type of p)** in bits. A case is called *flagged* when the cue is at least 2 bits.
- **Inside the call.** Gaps are binned at 50, 80, 110, 150, 200, 270 and 370 ms. Transitions (first bin → second), (second → third) over every non-wearer call that meets rule 1, on training dates, leaving out releases. P(j | i) = (count + 0.5) / (count of i + 4). The cue is **−log2 P(third bin | second bin)**.

## Score

Ridge regression of y, penalty 10 on slopes of features standardized on the training rows, free intercept, forecasts clipped to 0–1.

- **Base features**, all known at t: ln seconds from B's last start to t, number of role-1 starts and of other starts in the 10 s before a's start, ln seconds from p's start to a's start, number of clicks in a, duration of a in seconds.
- **Between model** = base + between-call cue. **Inside model** = base + inside-call cue.
- **Primary score.** Brier error averaged within a date, then over dates. Gain = 100 × (1 − between / base). Reported for each panel with the gain on each date, the range after deleting one date, the training frequency alone, and a refit without the largest development date.
- **Shift control.** With the fit fixed, replace each case's cue by the cue of every other case in the same recording and role, and average the error. Only cases in blocks with more than one cue value count.
- **Planned side views.** Cases whose target starts more than 0.6 s after t (by then no call in scope could still be running). The raw table of flagged or not against B next or not, by date.

## Decision rule

A panel is **supported** with at least 30 cases, 3 dates, 5 cases of each outcome and 5 flagged cases.

- **Pass:** gain of at least 2% in both panels, positive on most dates, positive slope on all development rows, lower error than the shift control, positive after removing the largest development date, and larger than the inside-call gain.
- **Fail:** a gain of zero or less on a supported panel, or a slope of zero or less on supported development.
- **Inconclusive:** anything else, including an unsupported panel.

No cutoff or feature will be changed after scoring. A rule found to be ambiguous while coding is added below as a dated note before the first score.

## What I have already seen

- The formats, the counts of each type label (23 labels, `1+1+3` is 55% of rows) and rows per tag.
- **Counts of cases by date under rules 1–7 without reading which role starts next:** development 181 kept (`106a` 10, `114b` 5, `119a` 6, `061b` 105, `078a` 18, `085a` 24, `090a` 13), of which 25 change type from p; later 39 kept, 6 changes. The stricter cue first intended, a drop relative to A's own previous transition, needs three calls in a row and left 10 and 2 cases. It was abandoned as untestable before any score. The decision time at the last click was chosen over a 0.6 s delay because the delay left 28 later cases.
- Outcomes of the owner's earlier unpublished tests on the same dates (a surprise in the second gap, a dip inside the opening and a forecast ending did not help predict B's next start or role).
- No outcome of this test.

## What the test can miss

Before scoring, the program plants an effect on the real cases with invented outcomes: B next with probability 0.35, raised by 0.2 or 0.4 when flagged. The share of 200 tries that reach a 2% gain with a positive slope on development is reported with the result.

## Commands

```sh
python3 -I experiments/coda-boundary/test_score.py
python3 -I experiments/coda-boundary/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --power
python3 -I experiments/coda-boundary/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/coda-boundary/check.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

`check.py` shares no code with `score.py`. It recounts the cases and the raw table and compares flagged with unflagged cases inside each date.

## Notes added before the first score

**2026-12-23, after coding, no outcome read.**

- The counts under "already seen" came from a first count that applied rule 1 as "all gaps listed, at least one" and left out rules 8 and 9. With the rules as written above the program keeps **163 development and 37 later cases**. Removed in order, development then later: rule 1 77 and 13, rule 2 265 and 74, rule 4 399 and 94, rule 5 113 and 14, rule 6 454 and 140, no target 22 and 5, early 9 and 2, tie 1 and 0, disputed 1 and 2, release 3 and 0, of 1,507 and 381 non-wearer calls.
- With the table learned on all development dates, 18 of the 163 development cases are flagged.
- **Planted effects, invented outcomes, 200 tries each:** no effect reaches the 2% gain with a positive slope in 5 tries; a lift of 0.2 in 40; a lift of 0.4 in 105. So the test finds a large effect about half the time and a moderate one rarely. A null result here will not exclude a lift of 0.2.
- Rule 2 takes the latest earlier start of the same role. Two such starts at the same instant are resolved by the later source line.
- When the largest development date is removed for the refit, it is removed from training and from scoring.
