# T-1493 · Pressure before a marked reply

[Report](../../theories/current/before-answer.md) · [Frozen rules and dated additions](plan.md) · [#1821](https://github.com/DenisSergeevitch/whales2human/pull/1821)

Use a directory D outside the checkout. The score verifies all 21 SHA-256 digests before reading the records. The check uses those same files. No audio, downloaded code or models are needed.

* Put the [S19A](../../SOURCES.md#s19a-retagged-deployment) file in S19A/ and [S01](../../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv in S01/ as in [inputs.sha256](../inputs.sha256). Gero and the Dominica Sperm Whale Project collected the observations. Assayag et al. supplied the retagging. Sharma et al. supplied the dialogue table. Separate data permissions unclear, link only.
* Put the [S06 v2](../../SOURCES.md#s06-depth-and-posture) MAT files in S06/ (Jacobs et al., CC BY 4.0). Take [these files](../translator/sensors.sha256) except 114a, 078c, 091a and 133a. Save [@yesetsissenov's wear estimates](https://raw.githubusercontent.com/yesetsissenov/whales2human/bc9f08023039d4dfd22b32d861d4913583ce358c/experiments/behaviour-labels/deployments.csv) from [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632) as deployments.csv directly in D. These are retrospective judgments from posture and records, with a 30 s buffer here. No new hand labels.
* Tested with Python 3.14.6, NumPy 2.5.5 and SciPy 1.18.1. From the repository root run

```sh
python -I experiments/before-answer/score.py "$D" > "$D/before-answer.txt"
python -I experiments/before-answer/check.py "$D" "$D/before-answer.txt"
```

Each `pair` line gives tag, S19A line (header 1), control start second, then for cue and control the first crossing bin / seconds to first B start. Infinity means none marked or measured within 20 s. The date rows give opportunities, dates, cue count, control count, wins, losses and equal-date difference. The program prints every exclusion category, tag, buffered coverage, overlap and clock check. Expect `34 identical matches. First, any, B for each arm: 11 17 14 13 13 6`. The second reader uses 100 ns ticks, direct prior intervals, reverse control search and Python medians. Codex wrote and ran both. It checks the calculation on identical recordings.

## Attrition and balance

Of 3,933 rows, skip 387 on the five tags named in the plan. Among 2,233 remaining outside starts exclude in order 24 prefixes, 556 competing starts, zero S01 conflicts, 37 outside buffered history, 1,499 without the gap and 22 outside the depth band. Of 95 remaining, 61 lack a control. All 34 issued pairs have pressure throughout and all cues have a corresponding S01 nonwearer mark. Masking starts later than the decision preserves the selected control. The 34 controls occupy 33 distinct moments. Within tags, one pair of cue windows overlaps, four pairs of control windows overlap and four cue/control combinations overlap across pairs.

The controls are on average 246 s earlier. Mean depths are 29.73 vs 32.62 m. Mean absolute paired differences are 6.54 m, .129 and .133 m/s over 4 and 20 s, .165 radians of pitch, 33.09 s of capped gap, 1.65 B and 3.03 outside starts in the past minute. Post hoc, 19 cue sides and 23 controls had a start in that minute. One cue side and 18 controls had no further mark during follow-up. Neither comparison proves continuous annotation ([#1512](../../theories/current/covered-calls.md)).

## Stress tests

* Requiring a margin over two seconds gives 11 vs 12. At −0.5 s line 710 loses its control and 14 others change controls (10/33 vs 11/33). At +0.5 s 16 change controls (12/34 vs 13/34). The nominal anchor stays fixed. These shifts probe sensitivity to alignment, with no measured bounds on clock drift, propagation or filtering delay.
* Requiring the same prior REC gives 6/17 vs 10/17. Removing tags flagged for movement on the body gives 2/14 vs 3/14 on three dates. The table labels, even if consistent across releases, cannot establish source identity, direct paths, absence of echoes or hearing. The prefix uses only two gaps but assumes a retrospective credit can be supplied by the decision second.
* The first run stopped during reporting on subtraction of NumPy booleans. Converting the indicators to integers fixed the summary. No rule changed. The cross-view check after the score uses full call shapes for diagnosis only. See the [dated note](plan.md) and [counterexamples](../../theories/current/before-answer.md#three-openings-on-two-tags).
