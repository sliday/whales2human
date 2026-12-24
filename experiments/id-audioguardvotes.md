# Five winning components confirm both outsider errors

In the broad #2540 panel, requiring two separate winning reference
components leaves every agreement decision unchanged. All six name 5560
against 5130 on 3 February 2005 using 1 February references. Clips
237–240 give four hits from 67 issues. Outsiders 256 and 257 give two
errors from 13 and five issues. **Every clip has the same five winning
components** (173, 177, 180, 181, 182). The two outsider clips also
belong to query components 237 and 238 alongside two hits. Connected
components indicate possible dependence, without proving that the
target impulses overlap or identifying their source.

## Frozen comparison

[Plan](id-audioguardvotes-plan.md) · [Decisions](id-audioguardvotes-decisions.csv) · [Date and clip counts](id-audioguardvotes-summary.csv)

Following audioguardconsensus f77b94f26, take one decision per query
clip, earlier date and unordered name pair. Agreement requires both
searches to issue the same name on the same pair of recordings.
Conflicting issued names anywhere within a method's group force refusal.
Empty issues cast no vote. Unlike cross-date dayvotes, the last column
counts distinct winning #2534 components within a single reference day.

Entries are hits / wrong member names / outsider errors. Remaining groups
abstain. All includes every calibrated slot, common requires both searches
to be available on query and references. Groups are rebuilt per subset.

| Panel | Method | One issue | Two issues | Two components |
|---|---|---|---|---|
| Broad all | Height | 1/4/8 | 1/1/8 | 0/0/1 |
| Broad all | Intervals | 0/0/0 | 0/0/0 | 0/0/0 |
| Broad all | Agreement | 4/0/2 | 4/0/2 | 4/0/2 |
| Broad common | Height | 0/0/1 | 0/0/1 | 0/0/1 |
| Broad common | Intervals | 0/0/0 | 0/0/0 | 0/0/0 |
| Broad common | Agreement | 4/0/2 | 4/0/2 | 4/0/2 |
| Unmixed all | Height | 1/1/5 | 1/0/5 | 1/0/0 |
| Unmixed all | Intervals or agreement | 1/0/4 | 1/0/4 | 1/0/0 |
| Unmixed common | Each method | 1/0/4 | 1/0/4 | 1/0/0 |

Broad all has 1,753 slots, 43 member and 39 outsider groups across
21 clips on 3 and 7 February. Common has 1,021 slots, 17 and 20 groups
across 19 clips on 3 February. Both labels could draw on two components
in 51/82 and 29/37 groups respectively. On common, height has five
conflicted groups and intervals six. Agreement drops competing issues
before voting and has no conflicts. This explains why agreement can
issue more often after grouping.

Unmixed all has 34 slots, two member and six outsider groups on six
clips on 3 February. Common has 20 slots, one and five groups on the
same six clips. Only two groups in either set support both labels
twice by component. Each common false name on clips 241–244 repeats
one winning 5561 example against two alternatives. The lone hit on
216 uses three winning components. This support imbalance can remove
all four errors mechanically. The broad result fails the planned
criterion for consistent improvement.

## Selection uses the supplied label

[Audit](id-audioguardvotes-selection.csv) · [Code](id_audioguardvotes.py)

Audioabsent d9db9feeb required a member and an outsider on the same
test date sharing the exact reference pair, with four different
components and joint maximum/minimum duration ≤1.10. The reconstructed
slot union matches audiopeakcut e169736df. On these same query clips,
enumerating historical alternatives using only three recordings under
the [planned filters](id-audioguardvotes-plan.md) yields 2,240 member
and 2,889 outsider slots before calibration. The companion requirement
keeps 1,771 and 1,856 respectively. Unmixed keeps 34/54 and 35/141.
This loss combines label selection and companion availability. Query
labels enter the vote audit only for evaluation, but the upstream
catalogue already depends on them. Neither the catalogue nor the
query sample supports an open-search accuracy estimate.

Use the local audioabsent, audiopeakcut and audioguardreject tables. Save [audioscreen clips](https://github.com/alitsvin/whales2human/blob/30d757392f5c7cfdbdda9a11001efc344d3a5448/experiments/id-audioscreen-clips.csv) and [components](https://github.com/alitsvin/whales2human/blob/9b268fb332c15303455960873776184ffd7c496f/experiments/id-audioindependence-components.csv) under `../inputs/`.
The script checks input hashes. Data credit to the Dominica Sperm Whale
Project via Paradise et al. [S07](../SOURCES.md#s07-wham-clips) and
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
python3 -IB experiments/id_audioguardvotes.py ../inputs
```
