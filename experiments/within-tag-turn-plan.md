# T01 · Does the same whale turn less before its own calls?

21 December 2026 · @sliday with Codex · exploratory

We predict smaller turns by a tag wearer before openings credited to that wearer than before other openings in the same recording.
In the [earlier study](https://github.com/sliday/whales2human/blob/fbf88e5d147f4daeaa6537c6807de4e511288cd6/theories/current/turn-before-call.md), the tag with the smaller turn received 15 of 18 tied credits.
The same rule worked as often one second earlier. A persistent difference between wearers could explain the result.
We now hold the tag and recording fixed. A change in the wearer's own posture could reflect preparation or recording conditions.
We do not know which other whale called or who heard it.

We know the prior results, release limits, role counts, clock checks, matching capacities and data fields.
We have not compared turns by credit on this sample. Earlier projects used these dates.
See [#79](https://github.com/DenisSergeevitch/whales2human/pull/79), [#37](../theories/current/entry-motion.md) and [#366](../theories/failed/local-turn.md).

## Records

- Use the [S01 dialogues](../SOURCES.md#s01-dominica-dialogues), [S19A](../SOURCES.md#s19a-retagged-deployment) and [S06](../SOURCES.md#s06-depth-and-posture).
  Exclude all four dates of the previous paired study (119, 078, 090 and 091).
  Also exclude returning wearers FORK (085a) and TBB (097a) from the primary comparison.
  Repeat with them included. Use 103a, absent from S01, as a separate S19A-only check.
- Subtract 7,446.3355 seconds on S01 133a as in the [clock check](recipient-pace-transfer.md).
  Use S01 REC and times after this correction. Require agreement with S19A on tag, onset within 5 ms, role and four positive gaps within 2 ms each.
  Require a unique link both ways before checking role. Blank Focal is unknown.
  Keep the original S01 recording boundaries even when S19A truncates or changes the name.
  Report a separate check requiring the same REC in both tables.
- Use only openings with five or more clicks. For 103a apply all single-table rules on S19A.
  Reject any other start from onset through click five on that tag in either table.
  Screen same-day equal-length series on different tags with all gaps within 2 ms.
  Exclude both credits if both claim the wearer. Otherwise use the alphabetically first tag.
  Screen each table separately. Omit targets missing any declared interval. Keep their recorded starts in history.
- Set the decision to the half-second grid point at or before onset minus 0.25 seconds.
  Require the target to be the first start after this decision in each available table. Exclude a start at the decision.
  Use measurements strictly before the decision. Require ten seconds of finite pressure, orientation and acceleration.
  Stop 30 seconds before release at file seconds 26830, 34260, 30655, 32175 and 23390 on 061b, 085a, 106a, 106b and 114b respectively.
  Use file limits otherwise. Report both 100b and 133b pitch coverage because the [previous plan](calf-stay-plan.md#input-exception-before-scoring) reported missing fields.

## Match without turn data

Count wearer and other starts separately on this tag over the last 30 seconds, including the left boundary.
Count all recorded starts, even outside the target excerpt. Missing marks do not establish silence.
Match one wearer credit with one other credit on the same tag and REC.
Require at least two seconds between decisions and a sum of absolute count differences at most one.
Sort by that sum, then absolute time separation, then wearer and other row numbers.
Keep pairs in that order unless either row already belongs to a pair. No motion enters this selection.
Report the exact count matches separately. Count openings, pairs, tags, dates and recordings.

## Score and challenge

At the decision and each second back through six seconds, take the last sample strictly before that endpoint.
Average cos(pitch) times (cos(heading), sin(heading)) over the last five samples at 10 Hz or six at 12.5 Hz, including that sample.
For each consecutive pair of averages take 100 times the absolute determinant as the turn score.
This measure reduces the weight of steep pitch. It cannot establish travel direction or velocity.

1. Count a success if the wearer's last one-second turn is smaller before the wearer credit. Give half credit for ties.
   Average within each date and give each date equal weight. Compare to 50% and to the preceding five turns' mean.
   Report the same choices at each lag of one through five seconds.
2. Compare the final turn minus the mean of the five earlier turns between the two credits.
   Also compare the share of prior calls from the wearer with one added to each count. Choose the higher share.
   Show every miss and the largest turn differences in both directions.
3. Reverse all paired differences together within each date. Enumerate all sign patterns including the original.
   Count results at least as favorable as observed. Report date and REC deletions without rematching.
   Check for overlap between different pairs' final turn windows, including their averaging samples.
4. On fixed pairs check exact REC, identical counts, 10 Hz only, and both prior call histories clear through 0.3 seconds before the decision.
   Use prior annotated ends for the last check. Also require both final windows below 60° absolute pitch as a separate check.
   Keep both members or neither. Repeat the main comparison with the returning wearers and on 103a separately.
5. Require 40 pairs on four dates for the primary decision. Retire this ranking on the sample at or below 50%.
   For a candidate require at least 60%, a win over earlier mean and each earlier second, and a sign fraction below 0.05.
   Also require over 50% after every date and REC deletion, after subtracting prior turns and on identical counts.
   Other outcomes are inconclusive. Report checks without changing the selection.

Separate implementations will check the pairs and scores. This is a within-wearer challenge to one explanation.
It cannot replicate a paired caller forecast without independent source assignments and a second synchronized tag.

## After the primary score

The smaller turn won 52/121 pairs and 36.38% by date. We retire that rule.
At three seconds earlier the score rose to 65.59% by date but only 60/121 across pairs.
We saw all six scores, the names, the deletion ranges and the window overlap counts.

As an exploratory check, link dates that share an S19A wearer name on scored tags.
Reverse whole groups together. Keep the original date weights.
In each permutation take the largest absolute departure from 50% across the six times.
This allows either direction and a choice of time. Compare it to the observed maximum.
Also report the pooled scores, the scores without 061b and the result after we omit both pairs in each overlap.
Keep the original matches. These checks cannot rescue a failed prediction.
