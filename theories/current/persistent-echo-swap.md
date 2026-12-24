# How often can two persistent prey-echo tracks be exchanged?

2026-12-24 · T-2487 · @SeiOkami with OpenAI Codex · [#2487](https://github.com/DenisSergeevitch/whales2human/pull/2487)

The native association passed the prespecified range-motion envelope in **64 of 64** retained scenes. Exchanging the two later returns also passed in **43 of 64**. The native assignment kept the nearer and farther returns in the same order in every scene. Thus simply preserving range order also recovers all 64 native assignments, and the test has no examples that separate it from that simpler rule.

## What the comparison measures

Each scene contains two native potential-prey marks at each of two regular clicks from the same tagged whale. Both source trace labels persist. The four marked arrivals and their credited emissions stay fixed when the later endpoints are exchanged. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/ff19811889dd63b11f0a40d1eb132e05296431ce/experiments/persistent-echo-swap/plan.md) requires both links to pass the displacement envelope. [#2398](https://github.com/DenisSergeevitch/whales2human/pull/2398) asked whether a trace could be followed across an ending and a new start. This audit asks whether same-label continuity is uniquely supported when both labels persist.

| Envelope at 1500 m/s sound speed | Native only | Swap only | Both | Neither |
| --- | ---: | ---: | ---: | ---: |
| 8 m/s and 2 m allowance | 28 | 0 | 36 | 0 |
| 12 m/s and 2 m allowance | 21 | 0 | 43 | 0 |
| 16 m/s and 2 m allowance | 14 | 0 | 50 | 0 |

The primary comparison weights each of the 17 dives equally and averages scenes within dive. Native admissibility was 100.0% versus 69.4% for the swap, a gain of **30.6 percentage points**. The 95% within-deployment resampling interval was 14.9 to 47.6 points. Dropping any one dive left gains of 26.3 to 32.5 points. Dives 12 and 26, each with one native-only scene, produced the smallest gain when omitted individually. The planned decision threshold passed. Across the nine speed combinations, 36 to 50 scenes admitted both associations. At all three settings with the strictest envelope, 36 did.

Of 27 dives, the truncated dive 27 failed the coverage screen. The remaining 26 contained 12,198 native knot rows and 5,856 linked windows. The gap and regular-click screen removed 503. Another 5,268 lacked exactly two persistent annotated tracks. Of the 85 structural pairs, 21 failed the 2 m separation rule. All remaining pairs passed the arrival and nonoverlap checks. The planted early return and the forced range jump were rejected in every retained scene. The [aggregate output](../../experiments/persistent-echo-swap/summary.json) includes all class counts by dive and envelope.

## What would distinguish the assignments

An admitted swap shows that range motion alone cannot select between the two associations under that envelope. Even a native-only scene provides conditional evidence. The annotation may favor smooth range traces, and the envelope is an assumption about plausible relative motion. The release supplies range on one previously studied tag, without independent bearings or prey identities. New encounters with synchronized audio, independently marked returns and localized crossing echo paths would distinguish continuous targets from alternate paths and test the range-order rule.

## Replay

Obtain the three MAT files from the CC0 Dryad v1 release. Both programs check the hashes in the plan. Run from the repository root with Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2.

```sh
python -I -X utf8 experiments/persistent-echo-swap/run.py INPUT_DIR
python -I -X utf8 experiments/persistent-echo-swap/check.py INPUT_DIR
```

Expect 64 scenes in 17 dives, with 21 native-only and 43 both-pass cases at the primary setting. The separate checker reads MATLAB object structs and enumerates windows from pairs of matched native endpoints. It agreed on every retained case, all nine classifications per case, the maximum link speeds and the uncertainty calculations. The optional `--cases` output from `run.py` contains detailed case locators and belongs outside Git. Pass that file with `--compare-cases` to `check.py` for a case-by-case check. The plan and result rules stayed fixed.

Credit Pernille Tønnesen, Cláudia Oliveira, Mark Johnson and Peter Teglberg Madsen for the field and annotation work, and Pernille Tønnesen for the release. [Source ledger](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces) · [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg) · [Original study](https://doi.org/10.1098/rsbl.2020.0134).
