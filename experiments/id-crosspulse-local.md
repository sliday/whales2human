# Post hoc diagnostic of relative level and slow spectral changes

[Plan](id-crosspulse-local-plan.md) · [Queries](id-crosspulse-local-pairs.csv)
· [Counts, temporal separations, dates and omissions](id-crosspulse-local-results.csv)

After the [original test](id-crosspulse.md), we asked whether spectrum
still favored the temporal partner when relative level favored a nearby
competitor. **The advantage weakened and failed one omission check.**
We cannot exclude effects of level or changing acoustic conditions.

Start with 793 transfer queries in 77 blocks. In 703 cases at least
one other matched B peak was closer to A in relative level. Taking
the closest in time among these competitors, spectrum won 56.98% of
comparisons. With the nearest competitor chosen first, 346 queries
in 76 blocks remained after requiring the competitor to win on level.
Spectrum won 58.88% of those comparisons. The unrestricted nearest
result was 66.41%. The query sets differ.

## Common blocks

Keep blocks supporting the same rule for all five prediction times.
Entries are weighted win percentages, with query counts in parentheses.
The timing-based candidate pool changes with displacement.

| Rule | Blocks | Aligned | −50 ms | +50 ms | −100 ms | +100 ms |
|---|---:|---:|---:|---:|---:|---:|
| Nearest | 32 | 64.2 (312) | 52.0 (141) | 43.7 (125) | 57.0 (115) | 50.7 (139) |
| Level first | 25 | 61.4 (207) | 43.0 (95) | 45.6 (82) | 55.3 (59) | 55.0 (87) |
| Nearest first, require level win | 25 | 65.6 (107) | 46.3 (62) | 50.1 (57) | 48.2 (41) | 53.2 (58) |

Level first failed the planned consistency check. Removing Oct 28
left 58.94% versus 59.70% at −100 ms. The nearest-first subset
remained above every displacement after each omission. Only six to
eight screen blocks supported all displacements per rule, below the
20-block minimum. We do not pool these with transfer.

| 2019 date | Level first, queries | Win % | Nearest first, queries | Win % |
|---|---:|---:|---:|---:|
| Oct 28 | 29 | 73.7 | 13 | 77.8 |
| Oct 29 | 20 | 65.7 | 11 | 58.3 |
| Oct 30 | 40 | 60.7 | 18 | 68.1 |
| Oct 31 | 27 | 55.8 | 17 | 60.0 |
| Nov 2 | 46 | 63.0 | 25 | 71.3 |
| Nov 5 | 45 | 49.5 | 23 | 58.2 |

The median separation of competing B peaks with level first was
501 ms aligned and 603–1046 ms after displacement. This imbalance
limits the control for slow drift. Even if a competitor is closer
in SNR, it may differ in noise spectrum or pulse geometry. This
diagnostic uses previously examined signals and cannot verify identity.

Run `python3 -IB experiments/id_crosspulse_local.py ../inputs` after
preparing the caches in the original replay. The level fields are
absolute SNR differences from A. All 1,263 unrestricted aligned nearest
choices and wins across both panels agreed with the original table.
