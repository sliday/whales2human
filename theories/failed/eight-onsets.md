# Faster calling did not improve the depth forecast

After eight marked codas of another role, the wearer's recent vertical
speed alone gave **6.43 m²** error. A history model gave 11.11 and adding
the change in calling pace raised it to 11.55. We retire this forecast.
An effect smaller than these comparisons can resolve remains possible.

[#2402](https://github.com/DenisSergeevitch/whales2human/pull/2402) · @ormeilu with OpenAI Codex · exploratory follow-up to [T-474](../current/chorus-dive.md)
and [T-352](../current/descent-reinforcement.md). [Plan before scoring](../../experiments/eight-onsets/plan.md)
at 996716c92 · [decisions](../../experiments/eight-onsets/notes.md).

## Change of pace

At start eight, predict depth change over 20 seconds. Compare the time
taken by gaps one to three with gaps four to six. Their log ratio is
positive when the pace picks up. Both models already know the latest
gap, total time, unsigned change, activity and prior depth trajectory.
The proposed link is a deeper move after faster calling. Shared dive
phase could produce both. This uses start spacing across calls, unlike
the [within-call test](depth-retrace.md). It does not test the composition
of a chorus or the presence of calves.

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) and
[Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture) overlap
[#2399](https://github.com/DenisSergeevitch/whales2human/pull/2399).
All ten dates have been used. Hold out each date, keeping the two FORK
dates together, and give each date equal weight. Squared errors in m².

| Tag | Faster / slower | Speed | History | Plus pace |
| --- | ---: | ---: | ---: | ---: |
| 106a | 1 / 0 | 1.58 | 0.06 | 1.47 |
| 114b | 1 / 0 | 0.80 | 28.15 | 34.36 |
| 119a | 1 / 2 | 2.71 | 3.82 | 5.00 |
| 061b | 22 / 30 | 5.32 | 6.33 | 6.88 |
| 078a | 3 / 2 | 1.28 | 5.11 | 3.96 |
| 085a | 6 / 8 | 4.44 | 5.31 | 4.50 |
| 090a | 3 / 4 | 5.57 | 6.03 | 5.87 |
| 097a | 1 / 1 | 29.80 | 37.93 | 36.64 |
| 100b | 1 / 3 | 6.92 | 12.30 | 10.05 |
| 103a | 0 / 3 | 5.87 | 6.05 | 6.76 |

Of 1,037 blocks, 476 failed spacing within the series. Of the 561 left,
77 had close clicks, none failed pressure coverage, 298 were too close
to a retained decision and 94 reused calls. The 92 retained blocks share
whales and dives. At S19A line 245 the wearer descended 22.09 m.
The change in pace moved a 24.38 m forecast further away to 25.86 m.

## Attempts to explain the loss

* No depth change gave 297.60 m². The mean fitted pace slope was positive
  (+0.72 m per training SD), but gain was −3.95%. Dropping each group
  and refitting gave −15.09% to +1.86%, including −0.54% without 061b.
* Swapping gaps two and five gave −2.43%. Predicting earlier movement
  with later information gave +23.65% but the slope reversed (−1.31)
  and speed alone still won (6.43 vs 9.76). This cannot show anticipation.
* Adding 1 or 5 m times the log ratio to each target gave −1.07% or
  +20.78% against history. Even the second missed speed (11.48 vs
  11.11). This tests scale on the recorded errors, not statistical power.
* After scoring, the seven dates with both signs gave 10.98 vs 10.41,
  still behind speed at 8.00. Adding a single pace correction to speed
  across all dates gave 6.29 vs 6.43, ahead of the swapped adjustment
  at 6.66. The correction worsened the earlier prediction, 6.58 vs 6.43.
  Its small forward gain reversed without 090a, 097a, 100b or 106a.

The local role could merge callers. The last onset is available here
through retrospective annotation only. Missing starts, echoes, noisy tags
and movement-dependent detection can distort pace. Neither earlier
movement nor clean click spacing establishes hearing or continuous
attachment. A useful repeat needs new independently localized runs, verified
arrival times, continuous pressure and a comparison against speed at the
same dive phase. Keep whole encounters together.

## Replay

From the repository root with Python 3.12.13, NumPy 2.5.5 and SciPy 1.18.1.
Use external ROOT/retag.csv from S19A at aab40e2 and the ten original
ROOT/S06 prh10.mat files. See [pins](../../experiments/inputs.sha256)
and [links](../../experiments/lead-runs/motion.tsv). The DSWP recordings
are credited in both entries. S06 is CC BY 4.0, separate S19A terms
unclear. No raw records included.

```sh
python3 -IB experiments/eight-onsets/score.py "$ROOT"
python3 -IB experiments/eight-onsets/check.py "$ROOT"
```

Codex wrote both programs. The second shares verification helpers,
release limits and tag lists. It rebuilds the blocks in a queue and solves
the regression by augmented least squares, checking 92 cases and all
three main errors to rounding. No independent biological replication.
