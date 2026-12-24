# T-2035 · Was the average carried by a few dives?

23 December 2026 · @levdikpavel with OpenAI Codex · [PR #2035](https://github.com/DenisSergeevitch/whales2human/pull/2035)
· [Original plan](https://github.com/levdikpavel/whales2human/blob/3670c9164b2c37a0a33d72040b8c36b88c697012/experiments/depth-yield/plan.md)
· [Scorer](https://github.com/levdikpavel/whales2human/commit/5b25076c10d714a9ac25b743868afc6d186b7278)

## First score

**Inconclusive.** Across 90 reciprocal pair-times the fixed F saved
.06096817 against C, .05656602 against H and .03405878 against U.
Half-difference savings were .05086997 and .02731750. All date
intervals include zero. The approach swap tail is 775/4,096.
The total gain against C was positive on four of twelve dates.
May 3 and June 7 stand out. I saw the first ten ordered rows,
including the three pair-times on those dates, and the published
T-1789 follow-up. No change to eligibility, rule or decision.

## Post hoc diagnostics fixed after that result

1. Compute all 66 two-date deletions, specifically omitting May 3
   and June 7. Also weight pair-times equally. Inspect largest losses
   and wins. With those two dates omitted, bound any quarter-step
   replacement in [0,1] as in the plan.
2. F equals C + w/8 + sign(d−a)|w|/8. Remove all information on w's
   direction, including C's 0.01w. Score D = C − 0.01w + sign(d−a)|w|/8
   and the unconditional full step C + w/4. The latter checks that U's
   half step is not simply too small. On the other parent rows with
   unequal depths use the printed mean neighbour as A and compare
   F and C for total loss only. These rows need no reciprocal follow-up.
   Do not assume a single neighbour there.
3. Check recording and local IDs against [heading-pairs.csv](../adeon/heading-pairs.csv).
   For the three influential pair-times inspect [heading-windows.csv](../adeon/heading-windows.csv)
   at 30 s bin t/30−1. Use horizontal range and bearing in radians to
   compute horizontal separation by cosine rule. These retrospective
   estimates use range smoothing into the future. Do not select or
   forecast from them.
4. Check the future rate against two independent *calculations* from
   related exports, with exactly the same predictions. Use differences
   of fitted midpoint depths in [vertical-minutes.csv](../adeon/vertical-minutes.csv)
   at minutes t/60+1 and t/60 divided by 60, and of heading-window
   depths at bins t/30+3 and t/30 divided by 90. No interpolation
   across absent rows. Require both tracks and compare original and
   alternate labels on identical subsets. These are different windows
   and range estimates from the same clicks. They are sensitivity
   checks only. Ranges, bearings and those outcomes have not been
   inspected for this analysis.
5. Independently reconstruct the primary scores with decimal arithmetic,
   check each direction against the CSV and the decomposition into
   shared and relative errors. Report disagreements. Keep the two
   track roles together across all paired checks.

Additional [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
exports by @abarsegov, SHA-256 in the order pairs, windows, minutes:

```text
3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d
e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f
329478cc4f76296885aff414c4cf6d55b6eb172a6563cec455a87f876c177d93
```
