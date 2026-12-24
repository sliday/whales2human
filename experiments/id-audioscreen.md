# The full S01 guard reproduces the audiobalance panel

The [post-score audit](id-audioscreen-plan.md) found 498 same-day
matches touching 861 of 8,719 [S01](../SOURCES.md#s01-dominica-dialogues)
rows. Exactly one pair touched any of the 231 linked 2005
[S07](../SOURCES.md#s07-wham-clips) clips. Both endpoints are linked,
**171 and 190**, with different catalogue names. Neither receives
credit. No unlinked row removes another clip. This conservative screen
does not establish that the recordings are copies or resolve the source.

The [eligibility mask](id-audioscreen-clips.csv) keeps 229 clips. Applying
it in all three roles leaves **2,656 of 2,955** audiolink triples,
43 of 44 queries and all five query dates. This is exactly the
audiobalance screened panel (8e827c16b, id-audiobalance.md), so the
[planned](id-audioscreen-plan.md) equivalence stop applies. Its pack
averages and deletion checks concern the same observations. They are
not a second replication or estimates over all 2,656 triples.

## Replay

Use the original S01 CSV from Sharma et al. and the Dominica Sperm Whale
Project, the [#2534 component table](id-audiolink.md#scope-and-replay) and derived triples from
audiolink 10b8baa60. The [script](id_audioscreen.py) verifies the three
checksums and saves only clip indices and eligibility flags.

```sh
python3 -IB experiments/id_audioscreen.py ../inputs experiments/id-audiolink-triples.csv
```
