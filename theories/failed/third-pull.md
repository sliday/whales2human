# T02 · A different call gave almost the same forecast

@AlexandrYZ with Codex · [#1589](https://github.com/DenisSergeevitch/whales2human/pull/1589)
· [Shared rhythm](../current/shared-rhythm.md) · [Frozen plan](../../experiments/third-pull-plan.md)

Retire the half-change rule. At the third click of B's call, predicting
the next gap from B's second gap missed by 98.233 ms on average.
Adding half the change between A's first two gaps reduced error to
96.192 ms. But borrowing that change from the previous eligible pair
in the same recording (wrapping around) gave 96.212 ms. This offline
control preserves the local mix of rhythms and breaks immediate pairing,
though seven singleton pairs cannot shift and some changes repeat.
A general tendency to shorten gaps could explain the gain.

Unlike [#1513](follow-gap.md), A's third recorded click must precede
B's start by at least 100 ms. Later A clicks may overlap B. At that point
B may already be following a stereotyped pattern. In CSV lines 751–752
A slowed, moving the prediction from 304 to 466 ms while B actually
sped up to 138 ms. Lines 1087–1088 instead improved by 174 ms.

Equal date weights, mean absolute errors in ms. Dates are year and day of year.

    date      pairs    own    paired  shifted
    2015-061   508  114.493  107.546  108.218
    2015-078    72  164.526  154.171  154.568
    2015-085   142  159.774  155.852  155.826
    2015-090    96  174.470  168.702  171.006
    2015-091    50   61.471   61.891   61.503
    2015-097    15   15.889   19.429   19.429
    2015-100    20  168.105  152.254  152.254
    2014-106    29   26.912   29.938   28.721
    2015-115     7   15.787   24.103   23.846
    2014-119    11  142.492  142.071  140.613
    2015-133     3   57.318   60.943   60.943
    2015-134    17   77.555   77.405   77.610

Own pace lost on 7/12 dates, but the paired cue beat the shift on
only four. Without 2015-061, own / paired / shifted were 96.754 /
95.160 / 95.120 ms. This fails the planned robustness test.

Of 3,840 S01 calls, choosing one tag per day removed 1,049.
134 exact REC groups left 2,657 adjacent pairs. In order, 350 failed
start spacing, 721 role assignment, seven prefix length and 592 lead
time. Seventeen lacked a fourth B click (nine after shorter A gaps,
eight otherwise). The 970 scored pairs contribute one target each.
2014-114 had one retained call. No fitting, new dates or independent
replication. REC boundaries and adjacent pairs can share encounters.
Stable file order breaks onset ties. An unstable sort gave 971 in
the independent recount. Post hoc removal of pairs touching tied
starts left 967 and still lost without the busiest date (95.198 vs 95.165).

[Sharma et al., 2024, Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues)
supply retrospective local roles and recorder times. Only prefixes
enter the forecasts, conditional on these annotations. No raw paths,
echo checks, clock error bounds, hearing or prior movement here.
The margin cannot establish arrival at B. No identified listener or
silence inference. Next test on new synchronized localized pairs with
B's prior calls and motion matched and direct arrival verified.

## Replay from repository root

Python 3, curl, stable sort and awk. No manual labels. Original CSV
has no separate license stated, so download outside the tree.

```sh
f=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv > "$f"
python3 -I experiments/third_pull.py "$f"
python3 -I experiments/third_pull.py "$f" --no-ties
tail -n +2 "$f" | LC_ALL=C sort -s -t, -k1,1 -k33,33n | awk -F, -f experiments/third_pull_check.awk
```

Python checks SHA-256. Independent streaming calculation expects 970 2.04069 (gain in ms).
