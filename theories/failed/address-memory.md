# T02 · Does a similar opening bring back the same voice?

**The latest eligible follower won on all four scored dates.**
It picked the next marked role 143 times in 197 choices. Looking
up the follower of the same caller's most similar opening scored
115. Where the rules disagreed, the latest follower won 50 to 22.
This retires one way to predict turn order. The intended recipient
is unknown.

Unlike [#111](https://github.com/DenisSergeevitch/whales2human/pull/111),
we do not compare a caller with a potential recipient's own sound.
At click three, find the two other roles with the most recent starts
in the preceding 30 seconds before the caller began. Search earlier
openings of that caller in the same recording with a known eligible
follower from this pair. Require examples for both. Pick the follower
whose cue minimizes the sum of absolute log ratios of the two gaps.
All training outcomes precede the current start.
See the [plan](../../experiments/address-memory-plan.md) at d374c9e.

## Correct forecasts by date

Recent means the candidate who started most recently. Latest means
the last eligible follower of this caller among the two candidates.
Frequent uses the more common follower, breaking ties by latest.
Reverse picks the opposite of the similarity forecast.

| 2015 date | Cases | Similar | Recent | Latest | Frequent | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 2 | 180 | 110 | 100 | 129 | 120 | 70 |
| March 19 | 7 | 1 | 4 | 5 | 6 | 6 |
| March 26 | 8 | 4 | 7 | 7 | 3 | 4 |
| March 31 | 2 | 0 | 2 | 2 | 2 | 2 |
| Total | 197 | 115 | 113 | 143 | 131 | 82 |
| Equal-date accuracy | | 31.35% | 75.05% | 82.65% | 72.47% | 68.65% |

Similarity edges recent by two pooled hits but loses the planned
equal-date comparison by 43.70 percentage points. Removing one date
at a time gives −60.12 to −24.93 points. Without March 2 the latest
follower scores 14/17 against 5/17 for similarity. Three dates are
tiny and roles and histories recur. Neither averaging scheme gives
an independent estimate of accuracy in a new encounter.

On role 1 callers only, similarity scores 33/62 versus recent 39,
latest 47 and frequent 40. Excluding disputed role 1 views removed
no scored case. A post-score check specified at b4eb929 excluded
six entries within 100 ms of click three. Latest still won 137/191
vs 110/191. This margin cannot establish reception or reaction time.

At CSV line 177, role 2's opening resembled line 169, followed by
role 3. Role 1 started next at 178 as latest predicted. At 379 the
similarity rule correctly picked role 2 at 380 while latest picked 1.

## Coverage and replay

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
Seven reused development dates, one primary tag per day. No April
2014 date yielded a choice. Of 2,453 rows, seven lacked three clicks,
490 had another start by click three or a tie, 1,475 lacked a unique
candidate pair and 182 lacked both follower histories. Of 299
remaining opportunities, 62 led to another start by the caller,
24 to an outsider and 16 lacked a marked start within eight seconds.
No target ties remained. The 197 scored choices span ten recordings.
Missing annotation cannot establish silence. The forecast is conditional
on one of the two candidates starting next.

Run `python3 -I experiments/address_memory.py ../sperm-whale-dialogues.csv`
with the pinned dialogue file outside the checkout. Each case prints
recording, current and next lines, nearest historical caller and
follower lines, caller and observed roles, five predictions in table
order and the cross-tag screen. No manual decisions. A separate
reverse search using products of gap ratios reproduced all 197
choices and predictions after accounting for tied starts.

The same local label can hide different animals. A single recorder
cannot separate echoes, establish direct paths or verify who heard
the sound. Shared activity and persistent turn order could explain
the result. Test stable caller-specific cues across independent
encounters with three localized animals and verified identities.
