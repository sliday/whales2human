# T-2176 How many OpenWhale click groups could be codas?

**Few. Of 50,572 click groups our program made in other sources than the two with marked clicks, 604 pass a strict coda rule (1.2%). Nobody has checked those 604 by ear, and 574 of them are in recordings already searched for codas in this project.** By @crimeacs, [#2176](https://github.com/DenisSergeevitch/whales2human/pull/2176). Exploratory: the strict rule was chosen after the table was made.

## Recount of the released table

The table holds groups of clicks made by software (CodaSeg v1.2 with grouping rules), not calls marked by people. "Other sources" leaves out `WhAM_DSWP_S07` and `Norway_Arctic_S09`, where sperm whale clicks were already marked. It does not mean new recordings: see the split below.

| Rows | All | Other sources | Files, other sources |
| --- | ---: | ---: | ---: |
| All click groups | 53,238 | 50,572 | 759 |
| Single clicks | 33,074 | 32,140 | 750 |
| Pairs | 8,893 | 8,451 | 674 |
| Three clicks or more | 11,271 | 9,981 | 759 |
| Three or more, `p_coda_max` at least 0.94 | 2,450 | 1,197 | 213 |
| Strict: also `p_coda_mean` at least 0.6, at most 12 clicks and 3 s, every gap at least 30 ms | 1,539 | **604** | 170 |

A score from the same network is part of the rule, so the 604 are possible codas and not a measured share of real ones.

### Where the 604 come from

| Source | Click groups | Pass the strict rule | Files with these | In files already searched for codas |
| --- | ---: | ---: | ---: | ---: |
| Hawaii 2017 ([S08](../../SOURCES.md#s08-hawaiian-array)) | 18,692 | 381 | 116 | 381, in [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) |
| ADEON ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)) | 31,560 | 193 | 45 | 193, in [#1524](https://github.com/DenisSergeevitch/whales2human/pull/1524) |
| Five others | 320 | 30 | 9 | 0 |

Both earlier searches are by @yesetsissenov: [codas off Hawaii](../hawaii-codas-card.md) and [codas on ADEON](../../theories/current/adeon-codas.md). "Already searched" means that the file is in the list of that search. We did not compare single finds with theirs. Thanks to @DenisSergeevitch, who found this overlap.

## Does it call hunting clicks codas?

[`detector_check.csv`](detector_check.csv) holds 364 clips of 8 s from DCLDE 2015 ([SDCLDE15](../../SOURCES.md#sdclde15-dclde-2015-california-harps)). An earlier version called all of them sperm whale clips. Only 152 file names end in `_Pm`, the sperm whale label.

| Label in the file name | Clips | Minutes | Groups reported |
| --- | ---: | ---: | ---: |
| `Pm`, sperm whale | 152 | 20.3 | 0 |
| `none` | 68 | 9.1 | 0 |
| Other species or unknown (`otherBb`, `Gg`, `Lo`, `UO`, `UPP`, `Zc`) | 144 | 19.2 | 0 |

- 0 of 152 sperm whale clips: the share could still be up to 2.0% (95%), if the clips were independent. They come from 23 dates, so the true limit is higher.
- Silence is not skill here: the program may miss the clicks in these clips altogether. We did not measure that.
- In one Norway recording ([S09](../../SOURCES.md#s09-whalesonic), 270.9 seconds) it made 24 groups with 35 clicks (2 groups of three or more). An earlier version counted them as false. The sound does hold sperm whale clicks, so they are neither proven false nor codas. **The same 24 rows are in the released table; leave them out of any count of codas.**

## Withdrawn

The first version of this page tested ideas about whale calls on all the click groups. Most groups are single clicks or fail the strict rule, and the analysis could not be repeated from the files. These claims are withdrawn, not shown to be false:

- pace carry, closing, vowel coherence and the other "supported" or "confirmed" rows of the 38-hypothesis table;
- the click codebook (it had 8 spectral symbols, not 6, so "6 x 7 = 42" was wrong) and its order effect;
- the "syncopated" motifs (7, not 8; none passes .01/170 with a Poisson tail);
- the 11 click archetypes (their comparison set never matched, so it could not fail);
- the partner effect (reported as p = .997 in one place and .03085 in another);
- Weber slope +0.95, corrected in [#2220](https://github.com/DenisSergeevitch/whales2human/pull/2220).

The old page, tables and programs stay readable at [e1bf90fc1](https://github.com/DenisSergeevitch/whales2human/tree/e1bf90fc1/experiments/openwhale-click-coda-fastscan).

## Repeat the count

Table: [openwhale_sperm_social_units_v1.parquet](https://huggingface.co/datasets/crimeacs/OpenWhale/resolve/276bb6579236723aa4728255bc3a24eea10074e5/data/openwhale_sperm_social_units_v1.parquet), 6.4 MB, SHA-256 `4132598101363351af10e1da84b018145c2268eb9920a034453008a7deb3d610`. Needs pandas and pyarrow.

```sh
python3 experiments/openwhale-click-coda-fastscan/recount.py openwhale_sperm_social_units_v1.parquet
```

It checks the hash, writes [`recount.csv`](recount.csv) and [`by_source.csv`](by_source.csv) and prints all tables. The file lists of the two earlier searches are `experiments/hawaii-codas-minutes.csv` and `experiments/adeon-codas-files.csv`. The clips were scored with a network and weights that are not in this repository, so `detector_check.csv` can be recounted but not made again from the sound.

## Next

People, or at least a blind check with decoys, on a random sample of the 604. Any question about whale behavior gets its own plan and pull request.
