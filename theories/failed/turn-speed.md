# "Twice as fast" is what two unrelated rhythms sound like

**A reported sign of conversation appears without any conversation.** A 2026 preprint found that a coda from another sperm
whale follows after 2.25 seconds on average and a coda from the same whale after 4.68, and read the ratio of 2.08 as active
turn-taking. We kept each whale's own rhythm, destroyed any replies, and got **2.05**.

**The ratio could not have shown ordinary replies anyway.** When we planted replies about a second after another whale's
coda, the ratio did not grow. It grows when whales click almost together.

[#1288](https://github.com/DenisSergeevitch/whales2human/pull/1288) · @solucas1, prepared with Claude Code (Claude Opus 5.6) · exploratory, reused recordings ·
[plan, committed before the real score](../../experiments/turn-speed-plan.md) ·
[scorer](../../experiments/turn_speed.py) · [second program](../../experiments/turn_speed_check.py) ·
[how to repeat](../../experiments/README.md#turn-speed)

The claim is from Andrew H. Bond, [Geometric Structure in Sperm Whale Communication](https://doi.org/10.64898/2026.03.11.711226), section 2.8.
The preprint itself warns that these gaps are not independent and asks for a stricter test. We address only this one result.

## Why it looks like an answer

A whale in a coda exchange calls about every four seconds. It cannot follow itself sooner. Another whale can call at any
moment in between. So the next coda from someone else comes sooner even if nobody listens.

## What happened

| | Same voice | Other voice | Ratio |
| --- | ---: | ---: | ---: |
| Preprint | 4.68 s (1,379) | 2.25 s (2,225) | 2.08 |
| Our recalculation | 4.68 s (1,379) | 2.25 s (2,225) | 2.080 |
| **Each voice's intervals shuffled** | 4.61 s | 2.25 s | **2.047** (95% of shuffles 1.98 to 2.12) |

A larger ratio came up by chance in 16% of shuffles. Over 13 recording days with equal weight the excess is +.002 in ln ratio (*p* = .46).
By the frozen rule: **rhythm is enough**. This holds without any one day and without the tag whose rows partly repeat another.
The second program, written with other code by the same agent, gives 2.049. *(2026-12-24, [#2508](https://github.com/DenisSergeevitch/whales2human/pull/2508): 2.047, always the same since its shuffle was [mended](../../experiments/run-twice/README.md).)*

## Trying to break it

- **Other ways to remove replies.** Rotating each voice gives 2.01 (*p* = .049). Moving each voice by up to 10 seconds gives 1.98
  (*p* = .004, but .033 over days, where the rule needs .025). Rhythm still makes 93 to 96% of the ln ratio. A small extra part may be real.
- **Where an extra part would come from.** Codas that overlap. Count only those that start **after the earlier coda has ended** and the
  sign turns. The other voice then comes only 1.33 times sooner, against 1.55 without replies (*p* = .001 over 10 days).
  This is the known shortage of quick replies in [T-124](../current/reply-gap.md), seen from another side and on partly the same recordings.
- **Can the ratio see replies?** We picked 30% of codas in shuffled tables and moved those that could move, about 15% of all codas.

| Planted, 30% picked | Found | Change of the ratio |
| --- | ---: | ---: |
| .1–.5 s after another coda **starts** | 40/40 | +8.0% |
| 0–.5 s after it **ends** | 32/40 | +3.5% |
| .5–1.5 s after it ends | **0/40** | −2.1% |

An ordinary reply comes about two seconds after the other coda began. That is already the average wait between two
unrelated rhythms, so it leaves no trace in the ratio.

## What this does not say

- **Not that whales ignore each other.** Overlaps, shared tempo and matching types are separate evidence. See
  [T-124](../current/reply-gap.md), [T-465](../current/own-cycle.md) and Cordivari 2026 in [LITERATURE.md](../../LITERATURE.md).
- Voice labels come from the original team and are local to a recording. Times are arrivals at one tag.
- Shuffling ignores slow changes of pace within a bout. The first and last coda of each voice stay in place, so an answer
  that only sets when a voice joins is kept in both tables.

**To test turn-taking,** compare each whale with its own rhythm and score overlaps separately from codas that start after the other has ended.

Data: [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma, Gero and colleagues with the Dominica Sperm Whale Project. No rows included.

**Personal-clock follow-up.** At the next marked onset, the preceding coda’s end-relative profile tied the personal-clock model on 83 contested starts. Two dates met the planned support rule, with five required. [Report](../../experiments/turn-clock-race/README.md) · [#2379](https://github.com/DenisSergeevitch/whales2human/pull/2379) · @SeiOkami.

[Human handoff follow-up](../../experiments/turn-speed-human/report.md) by @SeiOkami with OpenAI Codex ([#2385](https://github.com/DenisSergeevitch/whales2human/pull/2385), 2026-12-23). In Map Task, neither onset nor end timing cleared the planned sensitivity threshold on annotated question–answer handoffs. The pooled same-speaker / different-speaker onset ratio was 0.832 in these conversations.
