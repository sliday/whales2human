# Next buzz: development output and frozen cue

Committed before `next_buzz.py DIR test` was run. Plan:
[next-buzz-plan.md](next-buzz-plan.md). Only DSWP 2014–18 rows were read
by this step.

`python3 -I experiments/next_buzz.py DIR dev` printed:

```
DSWP 2014-18 (development): listed buzzes 3686
  excluded, no next listed buzz in the same dive: 272
  excluded, gap in order before the buzz: 160
  excluded, missing depth or vertical speed: 0
  excluded, missing cue: 1
  excluded, missing elapsed or previous wait: 0
  scored 3253 buzz ends, 239 dives, 20 tags/whales
  ramp-up <= 0.05 s floored: 1
  rival R leave-one-whale-out MSLE (whale mean) 0.446673, MAE 57.65 s
  +log_ramp   gain -0.000317 [-0.000897, +0.000126]  positive 11/20  all-DSWP coef +0.0075 per SD
  +log_dur    gain -0.000067 [-0.004722, +0.005278]  positive 8/20  all-DSWP coef +0.0617 per SD
  +rate       gain +0.010155 [-0.001890, +0.026451]  positive 12/20  all-DSWP coef -0.1005 per SD
  +peak       gain +0.009731 [-0.001943, +0.025680]  positive 10/20  all-DSWP coef -0.1005 per SD
  +ramp_share gain +0.000549 [-0.001683, +0.003281]  positive 10/20  all-DSWP coef -0.0402 per SD
  sensitivity, R + dive-start elapsed, +log_ramp   gain -0.000295 positive 11/20
  sensitivity, R + dive-start elapsed, +log_dur    gain +0.000520 positive 8/20
  sensitivity, R + dive-start elapsed, +rate       gain +0.009812 positive 14/20
  sensitivity, R + dive-start elapsed, +peak       gain +0.009443 positive 11/20
  sensitivity, R + dive-start elapsed, +ramp_share gain +0.000588 positive 9/20
SELECTED primary cue by the plan's rule: rate
```

**Frozen cue: median click rate (`rate`).** It is the only candidate whose
leave-one-whale-out gain was positive on at least 60% of whales (12/20,
exactly at the threshold). Its coefficient is negative: a buzz with a
faster median click rate is followed by a shorter wait to the next buzz.
The literature default, log ramp-up duration, lost on development
(−0.000317), so the prior about costly Type B chases did not hold here.
The development gain is small (2.3% of rival MSLE) and its whale-bootstrap
interval includes zero, so a held-out pass is not expected to be easy.

Note: [T-590](../theories/current/tempo-pause.md) already reported on the
same CETI rows that a faster median click rate predicts a slightly shorter
*pause* (last click to the next echolocation train). That pause is the
first part of our wait. The cue was chosen by the plan's rule on DSWP
alone, but its held-out direction is not independent of that published
pause result.

Note added after the independent review (post hoc): the "dive-start
elapsed" sensitivity above uses `buzz_end_s` (`next_buzz.py`, line 53).
The plan says `buzz_start_s`. It did not affect the choice of cue.
