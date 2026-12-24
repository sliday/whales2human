# caller-own-turn: development selection (frozen before the held-out run)

Plan: [caller-own-turn-plan.md](caller-own-turn-plan.md). Command:

```sh
python3 -I experiments/caller_own_turn.py --retag "$D/S01/retag.csv" --tags "$D/S06" --dev
```

Development dates only (13 tags, 7 dates): 2,149 points, 633 with an own coda
in (t − 5, t] (C1), 42 with a fast-opening own coda (C2). Mean outcome 8.98°.
Abstentions: steep pitch (|pitch| > 60°) 1,041 grid times, edge/release 93
(all on 106a, after its release cut).

| Cue | Leave-one-date-out mean MSE gain (deg²) | Positive dates |
| --- | ---: | ---: |
| C1 any own coda | **+0.1291** | 5/7 |
| C2 fast-opening own coda | −4.6066 | 1/2 (only two dates had ≥ 5 cue points) |

Per date for C1 (gain = rival MSE − cue MSE): 2014-04-16 +0.413, 2014-04-24
+0.486, 2014-04-29 −1.039, 2015-03-02 +0.249, 2015-03-19 +0.118, 2015-03-26
+0.859, 2015-03-31 −0.182. The gain is about 0.1% of the rival MSE.

**Frozen cue: C1.** Model fitted on all 2,149 development points: the cue
adds +1.43° to the predicted 10 s net heading change; standardised weights
const +8.978, turn0 +3.214, turn1 +0.645, depth +0.003, vspeed −0.706,
pitch −1.419, absroll +1.055, rollsd +0.149, activity +0.836, ownhist −0.914,
elapsed −0.788, C1 +0.651.

`FROZEN_CUE = "C1"` was set in the scorer in the same commit as this file,
before any held-out date was loaded.
