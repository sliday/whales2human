# Plan · Does a whale off Hawaii hold back for two seconds after another whale's coda?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · 22 December 2026 · written before the score. The score had not been run on the real Hawaiian times when this was committed.

## Question

After another whale's coda ends, a tagged whale off Dominica starts fewer codas for about two seconds. [T-1402](../../theories/current/pause-summary.md) sums up 18 pages on this and leaves open: **does it exist outside the tags?** The one other collection, remote recordings from the same Dominica population, gave 0.44, and 18 of its 20 cases may come from one day.

Here the next move is simple: the listener starts a coda now, or it waits. We ask it in another ocean, of other clans, recorded by another team, where **direction** says who called and no annotator of a tag is involved.

| Explanation | What it predicts here |
| --- | --- |
| Whales leave each other room after a coda | Fewer starts in the 2 s after a near caller's coda, at the same time since the listener's own last coda. No such drop after groups kilometres away |
| The pause belongs to the tags, their annotation or that population | No drop. Ratio near 1 |
| Our method makes the pause | A drop of the same size in worlds where close timing was destroyed, and after the far groups |

## Data

All are tables that others derived from NOAA's 2017 towed-array survey ([S08](../../SOURCES.md#s08-hawaiian-array)). No sound is read. Digests: [inputs.sha256](inputs.sha256).

- **Four encounters**, 16 July, 31 July, 18 September, 28 October: 1,052 calls of @ponikarovskii's [#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437), from click tables of [T-1171](../../theories/current/side-by-side.md).
- **19 July**: 507 calls of groups A, C and D on seven straight legs, table of [T-1090](../../theories/failed/distant-groups.md), group labels of @svetamorag's [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475). The groups are about 7 km or more apart. **Same hydrophones, same detector, same minutes, no neighbours: this is the control.**
- **Tags** ([S19A](../../SOURCES.md#s19a-retagged-deployment)), only to check the rule where the answer is known.

Five encounters, all reused, none used for this question.

## Definitions, taken from #1437 where it had them

- **Same caller**: delays less than 1 ms apart, about 2°. **Another caller**: 1 ms or more. **Far caller**: another group on 19 July. Later copies of an echoed call are dropped.
- **A silence** runs from the end of a call to its caller's next start, if that comes within 30 s.
- **Cue**: a near caller's coda ended in the last 2 s, end included in the window. Prediction time is the start itself; only codas already ended count.
- **Score**: at every start, compare the silence that ended with all silences of the same encounter that had lasted as long. Cox model of [T-465](../../theories/current/own-cycle.md): cue, log(1 + other near codas that ended 2–60 s ago), log(1 + own codas in 60 s), ridge 1. HR below 1 means a pause.

## A fault found before scoring

T-465 follows a silence to the end of the spell of calling. **On these sparse calls that rule makes a pause out of nothing.** We moved every track by 10–30 s, which keeps bouts and own rhythms and destroys close timing. HR should be 1 and was 0.81 to 0.84. After a caller's last coda the spell goes on only *because others call*, so the silent time that enters is time just after another's coda.

Two changes, both chosen on such moved calls only:

1. Only silences that end in an own start within 30 s count. Whether one enters no longer depends on other callers. HR in moved worlds: 0.93.
2. The rest is divided out: the reported HR is the raw one over the median of 400 moved worlds.

**On the tags the old rule is sound**: 0.98 in moved worlds, and the real value was reached in none of 200. This is not a correction of T-465.

## Reading

*b* is the corrected log HR. Its standard error is the largest of three: leaving out 10-minute blocks in turn, the grouped sandwich over the same blocks, and the spread of the moved worlds.

| Reading | Condition |
| --- | --- |
| **Evidence gap** | fewer than 100 starts or fewer than 20 expected in the cue window |
| **Transfers** | 95% upper limit below 1, at most 5% of moved worlds as low, HR below 1 without any one encounter, and lower than after the far groups |
| **No pause as large as x**, for x = 0.44 (remote), 0.68 (tags 2018), 0.78 (tags 2014–16) | one-sided 95% lower limit above x, and HR above x without any one encounter |
| **Undetermined** | anything else |

We will say "does not transfer" only if **0.68** is excluded. If only 0.44 is, the tag-sized pause stays open.

## Can it succeed?

`--power`, 100 moved worlds each. A listener due within 2 s after a near coda waits them out with probability 1 − pause.

| Planted | Transfers | Excludes 0.44 | 0.68 | 0.78 |
| --- | ---: | ---: | ---: | ---: |
| none | 4% | 96% | 83% | 51% |
| 0.78 | 36% | 64% | 22% | 7% |
| 0.68 | 61% | 39% | 5% | 1% |
| 0.44 | 99% | 1% | 0% | 0% |
| 0.68, coda reaches the listener up to 1.3 s late | 30% | 70% | 32% | 11% |
| 0.44, the same | 62% | 38% | 7% | 0% |

Strong for a pause of 0.44, fair for 0.68, weak for 0.78 or for listeners about 2 km from the caller.

## What we had already seen

- **We expect no pause.** #1437 prints pairs of starts per second of lag: 20.0 at 1–3 s and 20.1 at 3–10 s. #1475 prints 0.87 at 1–2 s and 0.93 at 2–3 s, relative to 3–10 s. On the tags such figures are near 0.4. Nobody drew the conclusion, counted from the *end* of a coda, or held the listener's own rhythm fixed. So this is **exploratory**, not a blind test.
- The tags' result, from T-1402.
- **Not computed:** any count or HR of this rule on the real Hawaiian times.

## What it cannot show

- #1437 found that these callers hardly share bouts. If they were not exchanging codas, a pause between partners would not show. We report the 2 s in parts, 19 July and the other four apart, and after the far groups.
- Whales side by side are one caller here. Who heard whom is unknown.
- A missed coda weakens a real pause. Of planted calls 93% came back in #1437.
- It says nothing about causes, meaning or Dominica.

## Order of work

Plan, scorer and digests are committed first. Then `--score` runs once. A second program, written from this plan, recounts.
