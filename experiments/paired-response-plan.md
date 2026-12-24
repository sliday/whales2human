# Does a whale level out after its partner takes the next turn?

23 December 2026 · @loglapa with Codex (design and access checks) · [T01](../theories/current/dive-intention.md) · exploratory, frozen before scoring.

On the same Dominica pairs where [#436](../theories/failed/paired-swing.md) tested unsigned swing and [#1361](../theories/failed/even-pitch.md) tested angle matching, predict **less absolute pitch on B after A calls immediately after B**, compared with A following another nonwearer mark. Holding level could sustain an exchange even when A is tilted differently. The rival is ordinary recovery after B's own vocal effort or shared surface travel. Check for leveling already underway. Prior summaries including [#429](../theories/current/heard-call.md), [pitch persistence](../theories/failed/recipient-pitch.md), [righting](../theories/failed/righting.md), published link counts, local PR list and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) discussion seen. No new movement outcomes inspected.

## Records and clocks

Use [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) and [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture) as in [paired swing](README.md#paired-swing), verifying its inputs.sha256 and recipient-pace.sha256 pins (S14 alias). Use only these pairs, with fixed whole-record Y minus X offsets in seconds from [#436](paired_swing.py).

| Date | X / Y | Offset |
|---|---|---:|
| 2014-04-29 | 119a / 119b | −1870.161 |
| 2015-03-19 | 078a / 078c | −2466.838 |
| 2015-03-31 | 090a / 090b | −1449.715 |
| 2015-04-01 | 091a / 091b | −2000.202 |
| 2016-05-12 | 133a / 133b | −109.238 |

All spent, no training or reservation. Keep all tags, S01 copies, excerpts and reannotations together by date. Exclude unknown dates. Also pool March 31 and April 1 as one sensitivity group for shared wearers. Expect no eligible 133b credits. No independent replication.

Reproduce #436 links. Within each pair use all roles, 3–41 clicks, positive first n−1 ICIs. Start at TsTo, end at start plus their sum. Require equal count, each corresponding gap within .002000000001 s and start and end differences within .5 s of offset. Reject either row with multiple links. Require A focal 1 and Whale 1, B focal 0 and nonblank Whale other than 1, each tag with a focal wearer row somewhere. Veto either row matching a wearer on the other tag by count and gaps alone if both rows are wearer credits. Treat this full-table screen as retrospective ascertainment. Audit links against 24/8/78/48/0, rerun with offsets ±1 s for accidental links and ±.1 s for stability.

## One decision per directed link

On B take the unique latest earlier TsTo among **all** rows on that tag. Reject ties, simultaneous current starts, invalid previous series by the same count and positivity rules, different REC or previous end outside [start−10,start]. Class S if previous row has wearer credit as above, C if nonwearer as above, else abstain. C can include a third whale. Ignore later rows including replies. No inference of silence.

Decide at B's last click +1 s assuming supplied credits and link. On each tag use index floor(10t) at local last click +1 s on B and +.5 s on A so A history ends by decision under the link tolerance. Sample zero at tag zero, fs 10 Hz. Use p in metres and pitch in degrees converted from radians. Cut before second 33440 on 119a, 31590 on 119b, 35570 on 078a, 32455 on 090b, otherwise at file end (#436 buffer). Require finite p and pitch throughout the preceding 100 samples on both tags. For each tag let d and q be mean depth and mean signed pitch over the last 10 samples excluding decision index, v and w their differences from means 40 samples earlier divided by four. No interpolation.

Match each S to one C with replacement on the same directed pair, 10–600 s apart by B decision, minimizing the sum over both tags of absolute differences in d/10, q/15, v/1 and w/5, plus absolute previous-to-current gap difference in seconds (start minus previous end, annotation only) divided by 5 and absolute decision separation divided by 600. Break ties by smaller B CSV line. No eligible C means abstain. Match before reading follow-up. This retrospective comparison may use later controls. Forecast itself needs only B history and current class.

## Score and falsification

Forecast B mean signed pitch over samples [40,50) relative to decision. Persistence predicts q. Trend predicts q+5w. Cue predicts .75q for S and q for C, a fixed quarter correction to horizontal. Drop pairs with any missing or nonfinite B pitch from sample 0 through 49 on either side, without rematching. Report mean absolute errors by class and date. Primary contrast is S minus C in absolute pitch reduction |q|−|future mean|, averaged over matches then equally over dates. Repeat reduction using the two 10-sample means ending exclusively at floor(10 × B onset) minus 50 and zero samples respectively for a pre-call placebo. Require those finite histories within the same recording cuts before matching. Apply sensor shifts to all sensor indices including placebo. Report differences in all matching variables.

Require ≥3 scored dates and ≥10 matches overall or call inconclusive. Retain as exploratory lead only if contrast exceeds both zero and placebo, stays positive deleting each date and pooling adjacent dates, and cue beats both baselines on S by equal-date error. Otherwise retire here. Recompute at common sensor shifts ±1 s and ±2 s relative to marks, requiring positive contrasts at all four shifts for retention. Report exact whole-date sign-flip upper tail including ties as descriptive uncertainty. Show exclusions by class, unique controls, repeated windows, date scores and contrary examples. Independently recount links and decisive errors from source rows. Mask later marks after fixing retrospective links to check forecast invariance.

Tag assignment relies on published deployment and cuts. Slips, sensor filtering, drift and label latency are unbounded here. B's local mark includes propagation if direct. No continuous raw audio verified for these pairs to resolve clipping, masking, echoes or competing paths. Abstain on physical order, confirmed identity, hearing and causation. A positive contrast could still reflect recovery from calling. Next compare against B's calls followed by no partner arrival under continuous coverage on new synchronized multi-dive pairs with independent localization and attachment checks.

Use one vote per S match even when a C repeats. Pool adjacent dates by recomputing the mean over their combined matches. Use the same date weighting for all contrasts and errors. The pre-call reduction uses B pitch only, earlier absolute mean minus later absolute mean. The sign-flip tail counts all 2^D sign assignments of D scored date contrasts with mean at least observed. Offset reruns change link counts only. Sensor shifts move both tags by the same amount, repeating eligibility and matching. Record an unavailable shift as inconclusive. Use absolute mean pitch as distance from horizontal, with no wrap adjustment.
