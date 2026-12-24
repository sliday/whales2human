# Plan · Does the late rhythm of W04's sharp sevens recur on other recordings?

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · parent [W04](../discoveries/fourth-click.md) · follows [#1289](https://github.com/DenisSergeevitch/whales2human/pull/1289)

## Question

[#1289](https://github.com/DenisSergeevitch/whales2human/pull/1289) found that in Dominica 2014–2015, gaps 4–6 of the 30 sharp calls reaching seven clicks repeat across bouts more closely than two voices merged into one row. That test reused W04's launch dates. Here those 30 calls become a fixed library, and sharp sevens from other recordings must resemble it.

If the sevens elsewhere are accidental merges, their late gaps should sit as far from the library as merges do. This concerns how one caller's row is annotated. No recipient, meaning or cause is claimed.

## Data and what is known

| Group | Source | Sharp sevens | Role |
| --- | --- | ---: | --- |
| 1981–1995 and 2018–2020, outside the launch set | [S28V](../SOURCES.md#s28v-caribbean-repertoires) sheet FULL, as selected in [T-28](../discoveries/fourth-click-new-encounters.md) | 8 | primary |
| Dominica 2005–2012 | [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` | 4 | primary |
| Birth, 8 July 2023, automatic annotation | [S05](../SOURCES.md#s05-birth-encounter) | 10 | secondary, one encounter |

W04 outcomes in all three groups are published and known. **When this plan was committed the three files had not been downloaded.** Known about the 12 primary calls: click counts, dates and first three gaps of the S28V cases, from the repository. No late gap of any of the 22 calls has been seen.

[S62R](../SOURCES.md#s62r-remote-codas) is left out because its late gaps are quoted in [a page we read](../theories/current/fourth-remote.md). May 2018 is left out because its hidden clicks were reconstructed by hand. Same population and possibly the same whales, so this is a transfer across dates, not across populations.

## Score

For each new sharp seven, take the largest absolute log ratio of gaps 4–6 to a library call, and keep the nearest of the 30. **T** is the median over the group.

References are merges made from S01 calls: *natural*, neighboring calls of different roles at their real offset, and *shuffled*, calls and offsets drawn at random. Both must pass as sharp sevens. A third reference, *other*, is 70 intact S01 calls of 7–8 clicks that open differently. It asks whether any regular call would fit the library. For each, draw 2,000 sets of the group's size.

**Verdict, for each group separately.**

- **TRANSFERS**: T is below the 1st percentile of all three references, and below the 5th percentile of all three after leaving out the date whose removal hurts most.
- **FAILS**: T is at or above the lowest 5th percentile. This would mean a different rhythm. It would not by itself show merging, so then compare T with the two merged references.
- **UNRESOLVED**: anything else.

The primary group decides. Birth is one date, so its second condition is the same as its first and its verdict stays descriptive. Stop if the sharp and mild counts differ from the published 8/24 and 11/712, 4/11 and 6/271, 10/22 and 7/607.

## Can it pass and fail?

Calibrated on S01 only. Development calls scored against the other dates' library have median .091.

| Natural merges among 12 | Below the 1% limit | At or above the 5% limit |
| ---: | ---: | ---: |
| 0 | .954 | .004 |
| 3 | .533 | .204 |
| 6 | .037 | .879 |
| 12 | .000 | 1.000 |

For the ten birth calls the first row is .897 and .018. So half merges would rarely pass, while a quarter would pass about every second time.

**Change before any new data.** The first version of this plan (`2b9af3c16`) had only the merged references. Ordinary calls with other openings lie at a median of .30 from the library, just inside its 1% limit, so almost any regular call could have passed. We added *other* before downloading the scored files.

**A control that we do not use as a gate.** Merges selected to slow smoothly are close to the library too (median .13). Intact calls would clear their 5th percentile only about 5% of the time with 12 cases, so the comparison is printed and decides nothing. Selective merging stays open whatever the result.

Report every call, including those that do not fit. Recount T, the baselines and the references with a second script.

```sh
python3 -I experiments/w04_tail_transfer.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --calibrate
python3 -I experiments/w04_tail_transfer.py --dialogues "$D/S01/sperm-whale-dialogues.csv" \
  --vachon "$D/S28V/rsos211737_si_002.xlsx" --older "$D/S01/DominicaCodas.csv" --birth "$D/S05/Haifa_annotations.csv"
```

## Added 24 December, after the result

Rules of the program that this plan left open ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). No result changes.

- **Material for the merges:** all calls of two clicks or more with positive gaps on the seven dates, in every tag view, except W04 sevens. The second call starts less than 300 ms after the end of the first.
- Two natural merges of one date count once if all gaps that both have agree within 2 ms. That leaves 66.
