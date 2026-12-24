# Plan · After W04's opening, does a quick fifth click tell which calls reach seven?

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · parent [W04](../discoveries/fourth-click.md) · follows [#1319](https://github.com/DenisSergeevitch/whales2human/pull/1319) and [#1323](https://github.com/DenisSergeevitch/whales2human/pull/1323)

## Question

W04 forecasts at click four, and most sharp openings still stop before seven. #1323 found that the Caribbean calls that do reach seven continue in a shared, fairly quick rhythm. If so, the fifth click should already separate them from calls about to stop.

**Rule.** The call has W04's opening (gaps 1 and 2 at least 220 ms, gap 3 of 15–160 ms) and a fifth click. Forecast seven or more clicks if gap 4 is **below 130 ms**. The forecast is issued at click five and uses no later click.

## Where the rule comes from

Dominica 2014–2015 ([S01](../SOURCES.md#s01-dominica-dialogues) dialogues, W04's development views), 429 calls with a fifth click on six dates:

| Opening | Fifth click | Reach seven |
| --- | --- | ---: |
| Sharp | Quick | 23 / 35 |
| Sharp | Slow | 7 / 28 |
| Mild | Quick | 13 / 64 |
| Mild | Slow | 5 / 302 |

We looked at cuts of 110, 120, 130 and 140 ms. Their adjusted odds ratios are 8.4, 9.7, 5.9 and 5.8. We chose 130 because it catches 75% of the sevens, against 62% at 120. The cut will not change.

## Test data and what is known

| Group | Reach seven | Role |
| --- | --- | --- |
| [S28V](../SOURCES.md#s28v-caribbean-repertoires) outside W04's launch set and `DominicaCodas.csv` 2005–2012 | sharp 12/35, mild 17/983 | primary |
| [S05](../SOURCES.md#s05-birth-encounter) birth, one encounter | sharp 10/22, mild 7/607 | descriptive |
| [S02](../SOURCES.md#s02-pacific-codas) Pacific | sharp 9/24, mild 9/87 | separate verdict, no direction predicted |

**This is only half blind.** We have already seen gap 4 of the 12 primary sharp sevens (10 are below 130 ms) and of the 10 birth sharp sevens (all below 130 ms), and the median for the other Caribbean and the Pacific sevens. We have not seen gap 4 of any call that stops before seven. So the open question is how many of those also have a quick fifth click.

## Score

- **Adjusted odds ratio** (Mantel–Haenszel) of a quick fifth click for reaching seven, within strata of sharp or mild opening and gap 3 in 20 ms bins. This removes what W04 and the third gap already say. The 95% interval resamples dates 2,000 times.
- **HOLDS**: the interval lies above 1, and the ratio stays at 2 or more after leaving out the date whose removal hurts most.
- **FAILS**: the ratio is below 1.5.
- **UNRESOLVED**: anything else.
- Report the four rows above for every group, including misses, and how many calls go past five at all.
- Report, without a verdict, the log-loss gain of a logistic forecast from adding gap 4 to gaps 1–3, trained on S01. On S01 this gain changed sign when 2 March 2015 was left out, because it depends on how common long calls are on a date.

## Main rival

A second voice merged into a row adds clicks **and** shortens gaps, so it could create this result by itself. We will apply the rule to merges of neighboring S01 calls and give the share with a quick fifth click. We will not claim that the caller plans the length, or that a listener uses the cue.

Stop if the counts above are not reproduced. Recount with a second script.

```sh
python3 -I experiments/w04_fifth_click.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --calibrate
python3 -I experiments/w04_fifth_click.py --dialogues "$D/S01/sperm-whale-dialogues.csv" \
  --vachon "$D/S28V/rsos211737_si_002.xlsx" --older "$D/S01/DominicaCodas.csv" \
  --birth "$D/S05/Haifa_annotations.csv" --pacific "$D/S02/pacific_coda_data.csv"
```

## Added 24 December, after the result

Rules of the program that this plan left open ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). No result changes.

- The odds ratio has no correction for empty cells, so it can be infinite in a resampled set of dates.
- The logistic forecast uses the logarithms of the gaps, standardized on S01, with a ridge penalty of 1 on every weight but the constant.
