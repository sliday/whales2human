# Unit labels and unseen-unit splits

T-1662 follow-up · [#2362](https://github.com/DenisSergeevitch/whales2human/pull/2362) · @SeiOkami with OpenAI Codex · 2026-12-23 · exploratory

For matched Dominica codas with three single-unit labels, S01 and the revised S28V labels gave identical decisions about which codas from other dates to exclude as members of the test unit. The legacy S28V labels admitted codas that S01 would exclude, with 4.22% mean disagreement across date pairs. The predicted extra disagreement under revised labels failed on this subset. Treating compound labels as literal categories changed the result.

[First plan](https://github.com/SeiOkami/whales2human/blob/e9a4a43adb4ac6913c516ba40ab0e50cec9c4ec1/experiments/unit-split-annotations/plan.md) · [Amendment frozen before the comparison](https://github.com/SeiOkami/whales2human/blob/b793462f4571d9bc7d3bec8b6fb0a8058c52aff9/experiments/unit-split-annotations/join-amendment.md) · [Parent overlap audit](../table-overlap.md)

## The same events under three label fields

Each eligible unordered pair represents a potential training coda and test coda on different dates. The same-unit decision is equality of the two labels within each view. Renaming units consistently in one view preserves every decision. For each date pair the denominator includes coda pairs called same-unit by at least one view. Each eligible date pair gets equal weight. An admission occurs when the alternative separates two calls that S01 groups together. An exclusion is the reverse.

| Label and match screen | Matched codas with eligible unit labels | Dates | Date pairs | Coda pairs | SG disagreement | FV disagreement | FV minus SG, descriptive 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Single units, 1.01 ms | 4,640 | 58 | 166 | 811,991 | 4.22% | 0.00% | −4.22 pp [−13.06, +4.62] |
| Compounds as literal categories, 1.01 ms | 6,662 | 68 | 301 | 1,775,326 | 5.65% | 41.57% | +35.93 pp [+11.73, +60.12] |
| Single units, 0.10 ms | 4,820 | 58 | 166 | 849,423 | 4.22% | 0.00% | −4.22 pp [−13.06, +4.62] |

The primary disagreement was 9,361 admissions and zero exclusions under SG, and zero of either under FV. All seven discordant date pairs involve 24 April 2016, where some S01 A labels appear as legacy A1. Omitting that date puts the primary contrast at zero. The full delete-group range is −4.49 to 0.00 points. The upper interval bound of +4.62 points is below the specified +10-point increase.

With compounds treated as categories, the revised view admitted 644,329 pairs and excluded 25,868, compared with 314,791 admissions and zero exclusions under the legacy view. The contrast without any one group stayed between +31.36 and +39.77 points. This diagnostic changes both coverage and grouping. A composite such as F-U has a different category string from F and U. Its physical membership requires observation of the callers or a documented field attribution. A result about biological unseen-unit performance therefore remains open.

## The first join failed

The plan assumed that the two numeric identifiers shared a namespace. The 8,719 S01 keys are one to four digits and the 18,063 FULL keys are eight digits. None coincide. The original test has zero eligible cases. The amendment fixed a reciprocal-unique match on date, click count and the full interval vector before any unit comparison. Of 8,719 S01 rows, 936 failed the click-count screen, 5 the gap screen, 323 had no FULL candidate and 702 had several. The 6,753 verified pairs lost another 2,113 calls to the primary label screen. Those abstentions overlap by field. The stricter tolerance yields more retained calls because it resolves some rival candidates. Same-date pairs were excluded throughout. Coda pairs repeatedly use the same calls and may share social units across recording groups.

## Inputs and replay

[S01](../../SOURCES.md#s01-dominica-dialogues) is the Sharma et al. 2024 release, with Project CETI and the Dominica Sperm Whale Project. Use `DominicaCodas.csv` at revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`. The article is CC BY 4.0 and separate table terms are unclear. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) is the Vachon, Hersh, Rendell, Gero and Whitehead 2022 workbook supplement `rsos211737_si_002.xlsx`, v1, CC BY 4.0. Use the `FULL` worksheet. Both file hashes are enforced. All comparisons use previously examined recordings. The study shares dates with the parent audit and uses no holdout. Only original code and aggregate results are distributed.

Run Python 3.11+ from the repository root with local paths to the two original files. No extra packages are needed.

```sh
python -I -X utf8 experiments/unit-split-annotations/run.py "$S01" "$S28V" --details
python -I -X utf8 experiments/unit-split-annotations/check.py "$S01" "$S28V"
```

The first command reports the table counts, coverage by date and every discordant date pair. The second constructs candidate sets by direct comparison and enumerates each eligible coda pair. It reproduces every directional date-pair count, including 811,991 supporting coda pairs and the −0.042169 primary excess. Add `--as-planned` to both commands to replay the original zero-match result. OpenAI Codex designed and implemented the comparison and its independent recount.
