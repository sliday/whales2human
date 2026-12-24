# W03 · Retagging changes which prior clicks count

**Both March 26 joint changes still qualify.** Three of their four
prior openings start earlier in the retagged table. All four histories
still open regularly, and the two negative recorder margins are
identical. The annotations exchange one farther non-joint opportunity,
so the native count stays 2/3 near versus 0/10 farther. The sample is
four excerpts of three reused dates.

The gate uses only the first four gaps. S19A histories 1753, 1882 and
1883 contain 15, 11 and 10 clicks, respectively, with internal pauses
of about 0.5–0.7 s. Neither decisive pair follows two five-click calls
in S19A. The gate tests an earlier group of clicks in each changed
history, so passing twice does not independently confirm the same rhythm.

22 December 2026 · @SeiOkami with OpenAI Codex ·
[#1716](https://github.com/DenisSergeevitch/whales2human/pull/1716) ·
[frozen plan](plan.md) · [W03](../../discoveries/paired-starts.md)

## Same pairs, different histories

The score reconstructs all 13 tagged [W03 pairs](../paired-starts.csv)
from [S01](../../SOURCES.md#s01-dominica-dialogues). Twelve pairs link to
distinct starts in [S19A](../../SOURCES.md#s19a-retagged-deployment) and
retain eligibility, near/far membership and joint status. For the two
joint pairs, the lag and earlier second-click margin also agree.

| S01 current | S19A current | S01 previous rows | S19A previous rows | Lag (ms) | Margin (ms) |
| --- | --- | --- | --- | ---: | ---: |
| 1784/1785 | 1754/1755 | 1779/1783 | 1751/1753 | 235.80000 | −48.65160 |
| 1917/1918 | 1884/1885 | 1915/1916 | 1882/1883 | 139.00000 | −115.49160 |

S01 row 1783 begins at click 11 of S19A row 1753. Rows 1915 and
1916 both begin at click six of their S19A versions, 1882 and 1883.
Their first five marks match within 0.0161 ms. In each table the
selected prior row has the same local role as its target. The prior
gate uses the *first* five marks of each complete row. Their four
gaps span 489.075 → 503.383 ms, 439.567 → 439.300 ms and
426.852 → 494.677 ms. The new opening gap ratios are 1.259, 1.292
and 1.258, below the 1.5 limit. The retagged histories still end
before the first target and start less than 16 s before their target.
The prior-boundary concern fails the planned test for these two pairs.

## Same denominator, different opportunities

S01 pair 1914/1915 abstains on the cross-table start link. The first
five marks of 1915 occur at clicks 6–10 of S19A row 1882, so it loses
its own start there. A different farther pair enters the native S19A
score, 1878/1879, corresponding to S01 1909/1910. In S01 the latest
history for 1910 is the single mark at row 1908. S19A selects its
regular row 1877 before 1879. The single S01 mark has no counterpart
within 0.1 ms inside that S19A history. Neither target pair makes a
joint split change.

| Panel | Near joint / eligible | Farther joint / eligible |
| --- | ---: | ---: |
| Original S01 | 2/3 | 0/10 |
| S19A on fixed S01 pairs | 2/3 | 0/9 |
| S19A native | 2/3 | 0/10 |
| Unchanged published May context | 1/1 | 0/5 |

Omitting March 26 leaves 0/0 near and 0/3 farther in all three tagged
panels. Omitting March 19 leaves 2/3 near and 0/8 farther in the
native panels (0/7 on fixed S19A pairs). Omitting March 31 leaves 2/3
near and 0/9 farther (0/8 on fixed S19A pairs). These are descriptive
checks on reused recordings. Shared marks and local role labels
cannot establish a caller, a direct path, or a reaction. The useful
next check would blind-mark the extent and source of the prior trains
on continuous, synchronized recordings.

## Replay

From repository root, set `S01` and `S19A` to the pinned CSV paths in
the [manifest](../inputs.sha256). The scorer verifies both versions
and prints all 13 pair dispositions, native gains and the table above
without the already published May line.

```sh
python -I experiments/source_replay.py "$S01"
python -I experiments/w03-history-audit/score.py "$S01" "$S19A"
```

A separate SQL query over starts and roles, with rational gap sums
at the decisive row locators, reproduced the selected prior rows,
opening gate, end-before-start checks, margins and the reason the
farther pair 1909/1910 is absent in S01.

**22 December 2026, implementation correction.** The first script
treated a one-click prior as unusable; the replay now treats its
regularity as false, as in #139. Both versions give fixed S19A 2/3 vs
0/9 and native S19A 2/3 vs 0/10. The native-only gain was checked
against its S01 counterpart after scoring.
