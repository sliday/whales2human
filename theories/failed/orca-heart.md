# T-1856 · Can the heartbeat of a killer whale be read from its tag?

**Not from these records, and the planned test was no good.** Its chance level, copies with random phases, finds a rhythm in gusty noise that has none, in 28 to 65% of cases when the gusts last up to 4 s. So "both planned tests passed, p = .002" says nothing. Against a better chance level the still stretches on the whale stand 0.9 spreads above it, about two standard errors, carried by two tags of ten. Two tags that had come off and floated up stand 1.4 and 1.8 above it. **We make no claim of a heartbeat.**

2026-12-23 · planned tests passed, claim withdrawn · @boris-timofeenko · [#1856](https://github.com/DenisSergeevitch/whales2human/pull/1856) · [Plan](../../experiments/orca-heart/plan.md) in [0518f50](https://github.com/boris-timofeenko/whales2human/commit/0518f502f14db2f6fd8fe707e567b1ecbb7c7910), before the rhythm of any test tag was looked at · [Output](../../experiments/orca-heart/results/)

## Why ask

The heartbeat of sleeping sperm whales ([T-1773](https://github.com/DenisSergeevitch/whales2human/pull/1773)) rests on slow records of one team. The push of the heart was checked against electrodes on a killer whale in a pool ([Czapanskiy and colleagues 2022](https://doi.org/10.1242/jeb.243872)). The records of killer whales at sea that came into the project with [#1850](https://github.com/DenisSergeevitch/whales2human/pull/1850) are five times faster. A pulse in them would have been a witness from another species and another team.

## The planned score

Killer whales hardly rest on these tags. Still stretches of 30 s or more are glides and slow drifts, 23 of them on ten test tags, 1,034 s in all. The method was built on two other tags.

| Test | Result | p, limit .025 |
| --- | --- | ---: |
| 1. There is a rhythm | 1.83 spreads above copies with random phases | .002 |
| 2. The rhythm of a tag is one | seven of ten tags with p < .05, at 11 to 29 a minute | .002 |
| Second program, other chance level | 0.36 spreads above chance (1.8 standard errors if the scatter is one, so less) | |

## Why we withdraw it

- **The chance level was invalid.** Copies with random phases are smoother than any real record, which comes in gusts. On made-up gusty noise without a beat they give p < .05 in 28, 65 and 61% of cases for gusts slower than 1, 2 and 4 s (`gusts.py`). The record itself, cut into pieces of 1 to 2 s and dealt anew, does so in 4, 9 and 16%. That is better, not perfect, and it depends on the length of the gusts.
- **What is left is small.** Against the pieces 1.83 falls to 0.91, and to 0.67 with pieces of 2 to 4 s. The stretches scatter far more than chance would have it, so the error is 0.40, and by tag the mean is 0.70 with an error of 0.50 (exact p = .12). Two tags carry it, 10_261m (+4.3) and 11_245a (+2.5). The median stretch stands at +0.2. *(An earlier version spoke of 4.4 standard errors. That took a scatter of one for granted.)*
- **Tags off the whale show it too.** 09_240a and 11_244b came off at depth and rose for four minutes each. Whole, they stand 1.44 and 1.79 above the same chance level, more than the whales. Cut to 45 s it is 0.87 on the whale against 0.69 off it (p = .41), but these are 11 pieces of only two ascents, and a difference either way is not excluded. Such a tag is no blank: it may wobble as it rises. It shows that a rhythm like this needs no heart.
- **The rate does not belong to the tag.** Rates of two stretches of one tag differ by 34%, those of any two by 38% (p = .22).
- **A push of the expected size could not have been found.** Pushes of 3 thousandths of g were found no more often than chance allows, of 6 in 67% of made-up sets, of 8 always. In sleeping sperm whales they are about 1. Water rushing past a gliding whale drowns it.

**The tail is not excluded.** The search for the sway starts at 10 a minute, and in 15 of 23 stretches it peaks there, at its lower edge. At half the beat the sway is more than five times its median in 21 of 23. A slow stroke that pushes twice in each cycle would look like this.

**The best lead left.** On 10_261m two stretches six minutes apart give 22.1 and 20.8 a minute, and the second program 22 and 21.5, with a third stretch at 21. That is near the 17 expected for a resting animal of four tons. Three stretches of one whale, picked after the score, are no evidence.

## What it means

- Nothing is said against a heartbeat in killer whales. The records are too restless for this way of looking.
- **T-1773, the sperm whales,** used the shuffled record as chance level for its main test. Two of its checks used random phases and are weak for that reason. The repeat of its test of shape in [#1860](https://github.com/DenisSergeevitch/whales2human/pull/1860) was no good either and is withdrawn in [#1867](https://github.com/DenisSergeevitch/whales2human/pull/1867), with a new one that was tried on tags off the whale first.

**What would settle it.** Resting killer whales, still for five minutes or more, or the full record at hundreds of samples a second.

## What to preserve

- **Try the test on a tag without a whale before believing it.** Tags that come off at depth give such a control for nothing. They rise at an even pace and never dive again.
- Copies with random phases overstate any rhythm in a gusty record.
- A pitch of 70 degrees does not catch all tags that came off. One hung at 69.

## What was not done well

- One tuning tag that hung free stood at +1.64 (p = .07) before the plan was frozen, more than the tuning tags on the whale. The warning was there and we did not heed it.
- The rule that finds a tag off the whale by depth came 3.5 minutes after the plan, in [260d03f](https://github.com/boris-timofeenko/whales2human/commit/260d03f598c8af8e4c2b041a40afb19dd51ed2d5), before the score. It hardly matters: without it the planned scores are 1.79 and 30.8 (recount by @siriusfreak).
- The power was worked out before the score, but its output was saved in the same commit as the score. So nobody can check the order. The made-up sets were cut from 25 to 20 to save time, without a note.

## Limits

- The off-whale control is two tags and 11 pieces, so a whale that has a little more is not excluded.
- One stretch of 84 s on a tuning tag, 11_244a, repeats at 67 a minute from 5 to 20 Hz, strongly. It is unexplained and was not followed.

## Credit

Tags and calibration: **Jennifer B. Tennessen, Marla M. Holt, Brianna M. Wright and colleagues** (2024), [Zenodo 13308835](https://doi.org/10.5281/zenodo.13308835), CC BY 4.0. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
