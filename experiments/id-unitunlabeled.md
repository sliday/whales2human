# Unnamed calls restore the missing unit for 86 queries at a cost on shared queries

Adding earlier S01 calls with IDN 0 and a single recorded unit gives the correct unit and at least one rival on **602 of 859 first-day queries**, up from 503. Supported IDs rise from 10 to 19 across 15 dates. The planned accuracy check fails. On the original 503 supported calls shape hits fall from 67 to 27 and equal-ID accuracy falls from 38.21% to 7.78%. Duration hits also fall, from 92 to 50.

## Coverage versus recognition

All 30 IDs and 20 dates stay fixed. Equal weights count abstentions as misses. Single-unit dates restrict additions only, using distinct raw S01 unit letters.

| Earlier history | Shape right | Wrong | Withheld | Equal ID | Equal date | Duration right / wrong / withheld |
|---|---:|---:|---:|---:|---:|---:|
| Named |67|607|185|9.03%|13.22%|92 / 582 / 185|
| Add zeros |59|685|115|12.45%|14.72%|71 / 673 / 115|
| Add zeros on single-unit dates |60|684|115|11.82%|14.46%|75 / 669 / 115|

* Of 338 calls missing their unit, **86 across ten IDs and seven dates** gain that unit and competitors. Shape moves from zero hits, 74 wrong and 12 withheld to 19 hits and 67 wrong. Duration gives eight hits. There are still 252 missing calls, 142 wrongly assigned and 110 withheld by shape.
* Another 13 calls of 5130 already had their unit but lacked a rival. They now all match. Thus the 99 newly supported calls give 32 hits, including seven more on 5712. These two IDs account for 20 of the 32. The 11 IDs with some new support include two already supported on other counts.
* On common support shape gains nine hits and loses 49. March 2, 2015 alone goes from 35 to seven hits on 5586. Six of ten supported dates lose hits outright, one gains and three tie. Overall macro gains coexist with fewer hits because calls per ID vary sharply.
* Single-unit dates alone restore 74 missing cases (18 hits) and retain 29 common hits. For example all 12 new 5720 cases depend on one earlier four-click call from March 25, 2008, a mixed date. None is correct.

## Evidence behind the extra history

Of 4,608 distinct prior zero-ID calls entering count-matched histories on 64 dates, 870 come from eight dates listing multiple units in S01. Mapped photographs include multiple units for 2,375 calls on 25 dates. These are date-level co-occurrences. They cannot establish simultaneous vocal activity.

For the 86 previously missing cases, 613 distinct added examples supply the recorded unit across 18 dates. Of these, 76 are on three mixed S01 dates, 578 lack a same-unit named S01 peer that day, and 125 are on five dates with a mixed photo cluster. Mapped daily photos show only the recorded unit for 287, that unit and others for 263, other units alone for 39 and no mapped units for 24. Photo rosters are retrospective, incomplete and used only for auditing.

S19A matches 1,548 added calls by catalogue number, including 31 of the 613. Every match repeats the unit, ID 0 and nonfocal status. No emitter is inferred from a recorder. [S01 documentation](../SOURCES.md#s01-dominica-dialogues) describes photo and acoustic evidence generally. No independent per-call localization was found for these added records. An unnamed call may come from a later named query individual. Earlier catalogue dates cannot guarantee a genuinely novel caller.

## Local verification

Unlike contextheld's S24G peer routing and contextunit's annotation audit, the unitfirst query panel and four same-count rules are fixed. The script compares every baseline prediction and unit list to unitfirst a0f896b2e. Each alternative recomputes daily mean interval shares and duration from earlier calls only. No ID is assigned to added records.

[Plan](id-unitunlabeled-plan.md) · [Code](id_unitunlabeled.py) · [Queries](id-unitunlabeled-queries.csv) · [Day and ID summaries](id-unitunlabeled-summary.csv) · [Daily counts of distinct additions](id-unitunlabeled-audit.csv) · [Prior dates for recovered units](id-unitunlabeled-donors.csv) · [Checks](id-unitunlabeled.txt)

Use openpyxl with [S1645B](../SOURCES.md#s1645b-dominica-sighting-records) and [S1054K](../SOURCES.md#s1054k-unit-association-history) from Konrad et al. as `../inputs/independentset/photo.xlsx` and `../inputs/independentset/units.xlsx`, plus Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment) as `../inputs/S19A/retagged.csv`.

```sh
python3 -IB experiments/id_unitunlabeled.py ../inputs experiments/id-unitfirst-queries.csv | diff - experiments/id-unitunlabeled.txt
git diff --exit-code -- 'experiments/id-unitunlabeled-*.csv'
```
