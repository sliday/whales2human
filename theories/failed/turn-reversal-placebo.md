# T-103 audit · Real versus state-matched pseudo-issues

**Inconclusive: the matched sample did not meet the frozen outcome support.** The T-103 cue still failed to improve held-out prediction on the matched real windows: 77 pairs over five dates had 7 real reversals and 16 pseudo-window reversals, below the required 10 of each outcome on both sides. Equal-date baseline Brier loss on matched real events was 0.151757 and rose to 0.152986 with the cue (saving −0.001229, relative gain −0.81%). The pseudo-window saving was also negative (−0.001364). The real-minus-pseudo contrast was +0.000135 Brier, but this does not satisfy the minimum outcome support and cannot identify a coda-timing effect.

This adversarial audit by @SeiOkami reuses the seven T-103 development deployments from S19A and S06. It does not add an independent date or biological replication. Real events and tags were already used in [T-103 / PR #103](turn-reversal.md). The first plan commit for [PR #1918](https://github.com/DenisSergeevitch/whales2human/pull/1918) accidentally recorded a zero-byte file; it was preserved. A complete plan followed in commit `9b10f3df0d1762b95fdbcb7a4daf38e4e9d2ed73`, with a dated checksum and gate correction in `76ec8efd099c9848a8781382cbfe026e91e00a8d`.

## Frozen comparison

The scorer reproduced all 322 original T-103 eligible development events and their leave-one-date-out predictions, then kept a subset with a same-tag, date-matched pseudo-issue chosen from integer-second sensor ticks. A pseudo-window had no S19A coda start of any role in the preceding 10 seconds or following 4 seconds and had a similar preceding turn, roll, pitch and pressure state. Each real cue and its original baseline/cue probabilities were carried to the matched pseudo outcome. The same heading reversal definition was applied at real and pseudo times. The contrast asks whether the frozen predictions performed better at actual coda timing than at matched times without an annotated coda; it does not establish silence or hearing.

| Date/tag | Pairs | Real reversals | Pseudo reversals | Real saving | Pseudo saving | Contrast |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 `sw119b` | 2 | 1 | 1 | +0.010544 | +0.010544 | 0.000000 |
| 2015-03-02 `sw061b` | 19 | 3 | 4 | −0.001807 | −0.000724 | −0.001083 |
| 2015-03-19 `sw078a` | 16 | 1 | 2 | +0.000295 | −0.000081 | +0.000376 |
| 2015-03-26 `sw085a` | 36 | 1 | 9 | −0.003079 | −0.004298 | +0.001219 |
| 2015-03-31 `sw090b` | 4 | 1 | 0 | −0.012099 | −0.012263 | +0.000165 |
| **Equal dates** | **77** | **7** | **16** | **−0.001229** | **−0.001364** | **+0.000135** |

Only five dates contributed pseudo matches; `sw106a` and `sw114b` had none. Removing the preselected high-leverage 2014-04-16 `sw106a` date therefore leaves the same contrast. The primary gate remains inconclusive because real outcomes had only 7 reversals and 70 non-reversals, not the required 10 of each. The apparent positive contrast is small, descriptive and under-supported.

## Post-score owner-review checks · 2026-12-23

Leave-one-date-out contrasts are descriptive and change sign: +0.000169 without `sw119b`, +0.000440 without `sw061b`, +0.000075 without `sw078a`, +0.000128 without `sw090b`, and −0.000136 without `sw085a`. Removing `sw106a` leaves +0.000135 because it had no pseudo match. This sensitivity is not a new gate.

The pseudo control is also imbalanced in recent annotated activity. By construction, all 77 pseudo windows have no annotated coda start in the preceding 10 s; 72 of 77 real windows do have at least one such start (only five do not). The comparison therefore cannot separate coda timing from surrounding call activity. This post-score screen weakens interpretation of the already inconclusive contrast; it does not alter the frozen outcome support or verdict.

## Reproduction and limits

From the repository root, with pinned `retag.csv` and seven S06 files in `$D` outside the checkout (Python 3.11, NumPy and SciPy):

```sh
python3 -I experiments/turn-reversal-placebo/score.py "$D/retag.csv" "$D/S06"
python3 -I experiments/turn-reversal-placebo/check.py "$D/retag.csv" "$D/S06"
```

The scorer verifies the S19A and S06 input hashes against the repository pins and writes [`result.json`](../../experiments/turn-reversal-placebo/result.json). The independent checker reconstructs each cited S19A issue, real and pseudo sensor outcome, state distance, no-call screen, non-overlap and date-balanced loss from source locators. It verifies the transferred predictions' loss arithmetic but does not independently refit the T-103 models or search every alternative pseudo candidate for a closer match. It passed for 77 matched cases over five dates. This remains an audit of reused observations; the pseudo windows do not measure what a whale heard, and the lack of annotation is not evidence that no sound occurred.
