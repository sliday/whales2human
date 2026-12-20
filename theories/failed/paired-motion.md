# T01 · The first two gaps did not improve a depth forecast

**Adding the fraction of opening time before click three raised mean squared error from 8.59 to 9.67 m².**
We made 137 forecasts on four dates. Continuing the possible recipient's recent vertical speed gave the lowest error, 7.47 m².
We retire this update for these recordings. The [recipient question](../current/dive-intention.md) remains open.
We also tested [all four gap proportions against continued speed](speed-correction.md).

@sliday with Codex · [Exploratory plan](../../experiments/paired-motion-plan.md) · [Replay](../../experiments/paired_motion.py)

## One call on two tags

We predicted how far a possible recipient B would move vertically in the 20 seconds after click five on B's tag.
Two tables credited the other wearer A with the call.
We divided the sum of the first two gaps by the sum of all four on B's recording.
We call that fraction h. We already knew the opening duration.

We used the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al. and the Dominica Sperm Whale Project.
We checked the same recordings against [S22](../../SOURCES.md#s22-retagged-dominica-codas) from Assayag et al.
We used depth and pitch from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture).
These observations overlap [F05](fast-listener.md), the [paired departures](../current/paired-voices.md) and
[earlier work on depth differences](https://github.com/DenisSergeevitch/whales2human/pull/49).

We kept unique matches within half a second on the [four aligned pairs](../../experiments/paired-motion-plan.md#one-observation-per-shared-opening).
Each corresponding gap had to agree within 2 ms, excluding the boundary.
We found 333 matches in S01 and 326 in S22. We found five in each table across 20 displaced offsets per pair.
We counted a match once, regardless of how many tags or tables contained it.

| Date | S01 links | Both wearers | Neither wearer | Failed S22 check | Competing start | Forecasts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 74 | 37 | 15 | 0 | 2 | 20 |
| 19 Mar 2015 | 11 | 0 | 2 | 0 | 3 | 6 |
| 31 Mar 2015 | 188 | 8 | 97 | 3 | 16 | 64 |
| 1 Apr 2015 | 60 | 6 | 2 | 0 | 5 | 47 |
| **Total** | **333** | **51** | **116** | **3** | **26** | **137** |

All 137 had movement coverage. We found no competing start during either opening on either table.
We used full annotations to check eligibility. The two tables can share errors.
On the aligned clocks, A's onset preceded B's fifth click by at least 135 ms in all cases.
The clocks depend on matching sounds. We lack independent locations, direct paths and evidence that B heard A.

## Forecast results

At click five we used both animals' earlier depth, pitch and recent activity.
We included depth separation, opening duration and B's movement since click one.
We compared this ridge regression with the same model plus h.
We fitted on the other three dates and gave each test date equal weight.
The simple forecasts used zero change or continued B's vertical speed over the prior two seconds.

| Date | No change | Continue speed | Movement model | Add h | Saving in m² |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 9.731 | 3.417 | 7.758 | 8.120 | −0.362 |
| 19 Mar 2015 | 2.359 | 10.191 | 7.529 | 11.968 | −4.439 |
| 31 Mar 2015 | 325.882 | 7.718 | 10.401 | 9.973 | +0.428 |
| 1 Apr 2015 | 576.839 | 8.552 | 8.673 | 8.612 | +0.061 |
| **Mean** | **228.703** | **7.469** | **8.590** | **9.668** | **−1.078** |

We required 80 cases on four dates with at least five per date.
We met that requirement. We missed the target of 5% lower error.
When we omitted each date in table order and refitted, savings were −2.958, +0.098, −15.054 and −6.191 m².
The direction depended on the six cases from 19 March.

- **Largest error.** On S01 rows 3417 and 3512, B descended 2.55 m.
  We predicted 11.03 m from the movement model and 11.30 m with h.
- **Largest loss from adding h.** On rows 1350 and 1501, B rose 0.08 m.
  We predicted descents of 3.04 and 5.25 m. This pair agreed on the opening but failed the full-call check.
- **Largest improvement.** On rows 1349 and 1500, B rose 2.40 m.
  We predicted rises of 5.84 and 5.12 m.

## Repeated calls and shared movement

Within each recipient's record, 102 of 129 adjacent forecast windows overlapped.
We split runs after gaps over 60 seconds between openings.
Using one event per run left 19 cases. Error rose from 46.781 to 50.764 m².
Requiring agreement on the full click count and all gaps left 133 cases. Error rose from 8.159 to 8.576 m².

For a separate outcome we subtracted A's depth change from B's over their corresponding 20 seconds.
Error fell from 6.941 to 6.933 m² for this comparison.
We cannot infer horizontal approach or isolate shared movement.

We rotated h within date and caller direction and refitted the forecast. All 137 values could move.
Of 999 rotations, 911 did at least as well as the real timing. The corrected fraction was .912.
Rotations can disrupt associations with duration and movement.
An independent implementation reproduced the row assignments and both forecasts within 0.000001 m.
These checks reuse the same four dates.

For a stronger test, use new encounters with synchronized locations, independent caller labels and continuous movement on both tags.
Compare the timing cue with continued vertical speed as well as both animals' prior activity.
