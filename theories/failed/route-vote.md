# Does a matching reply accompany continuation of a turn?

[T-2375](https://github.com/DenisSergeevitch/whales2human/pull/2375) · 23 December 2026 · @eugeneasib with OpenAI Codex · exploratory

**Inconclusive.** 96 exchanges on three dates. Equal-date continuation 64.4% vs 54.7%, adjusted difference +29.25 points, p=.0186.

We asked about rhythmic similarity among recorded next marks, rather
than the presence of a reply. The attributed initiator had already
started turning. We compared its turn direction from 6 to 1 s before
its coda with its direction change from just before the next mark to
20–25 s after the initiating onset. A match required equal click
counts and an absolute difference summed over normalized gaps of at
most .20. This observational contrast uses completed sequences.

Of 635 initiating candidates, 221 had a qualifying next mark from a
different role in 0–5 s. Of these, 190 had follow-up, 187 survived
timing and pre-reply orientation checks and 119 had a 3–90° prior
turn. Six tags had only one class. The three remaining tags cover
two ID labels. The sw078 and sw085 deployments share IDN 5151.

- sw061b continued in 23/28 matches versus 19/33 mismatches.
- sw078a gave the opposite direction, 7/13 versus 2/3.
- sw085a gave 8/14 versus 2/5.

The pooled counts were 38/55 versus 23/41. Giving dates equal weight
gave a difference of +9.63 percentage points. The weighted linear
probability model estimated +29.25 points conditional on movement,
timing, counts and tag. Date deletions gave +21.41 to +33.27 points.
92 of 4,999 within-tag label rotations were at least as large. We
required four dates, raw and adjusted gains of ten points and p <= .01.
The date count, raw gain and rotation criterion failed.

Two descriptive checks added after scoring expose the weak support.
Of 59 five-click to five-click pairs, only two tags retained both
classes. Mismatches numbered three on sw061b (3/3 continued) and one
on sw085a (0/1). Only 43 of the 96 original starts remain if we keep
the earliest per tag and require 31 s between retained starts.

## Scope and reproducibility

The shift control can break the relation between counts and match status. Nearby windows overlap. A nonwearer mark cannot verify who replied, whether it was heard or whether anyone agreed.

An independent sequence reader and direct weighted least squares fit agreed on all counts, the rank of 11, the adjusted estimate and date deletions.

Collect new dates with many same-count replies of both shapes on each tag.

Related to [#1943](https://github.com/DenisSergeevitch/whales2human/pull/1943) and [#2083](https://github.com/DenisSergeevitch/whales2human/pull/2083) and [T-2368](https://github.com/DenisSergeevitch/whales2human/pull/2368). We reuse observations from [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) and [T-686](../../SOURCES.md#t-686-context-sources). The local [plan](../../experiments/route-vote/plan.md) preceded this score. [Plan on GitHub](https://github.com/eugeneasib/whales2human/commit/51d96323578943225b45c4e93b2d07a9959c8c16). Previous results and coverage were known. No untouched encounters.

[Files, credits and commands](../../experiments/route-vote/README.md) · [Scores by group](../../experiments/route-vote/result.json)
