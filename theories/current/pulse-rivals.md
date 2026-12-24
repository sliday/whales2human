# T-1902 · Only six May pairs could test the early-click bias and none met the lag tolerance

[#1902](https://github.com/DenisSergeevitch/whales2human/pull/1902) · [First plan commit](https://github.com/weals-theater/whales2human/blob/5fab9d4a19edbb763f1ad70c56b70a76afd8bd40/experiments/pulse-rivals/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/pulse-rivals/plan.md) · [parent #1884](https://github.com/DenisSergeevitch/whales2human/pull/1884)

**Insufficient evidence for transfer.** The forward waveform search matched neither end in all six pairs from one day. In 65,536 later systematic records from 34 dates, even the shortest positive gap was 25.083 ms, outside the 2–10 ms test.

In [#1884](https://github.com/DenisSergeevitch/whales2human/pull/1884) nine S19A pairs matched the earlier pulse-interval reading only and none matched the later only. A second arrival might contaminate a reading on the first. The later archives can test different parts of that explanation. May has audio and Focal labels but one IPI field per series. The 2022–23 workbook has three estimates per mark but no Focal labels. Neither duplicates the original measurement procedure.

### First panel, real waveform shifts

We compared isolated marks of opposite Focal values more than 2 and at most 10 ms apart in the same May file. At each mark, find the strongest resemblance of its central millisecond to a later cut at a lag in that band. Compare each lag to the shared separation to within 0.10 ms. The control searches earlier cuts. These are unnormalized waveform matches. A loud competing arrival, an echo or a missed marking can win without being an internal pulse.

The 27 cuts contained 758 series. One had 42 marks, exceeding the parent ceiling. That left 4,379 marks in 757 valid rows. Scanning adjacent marks yielded four gaps at or below 2 ms and 14 in the target interval. None of the 14 had a third mark within the veto radius. Five failed the role or duplicate screen. Three of nine remaining comparisons failed the waveform requirements, leaving six across five files on 20 May 2018. None survived on 23 May. The three excluded later cross-tag copies and individual file locators print on replay.

| Earlier Focal | Pairs | Earlier only, forward | Later only, forward | Both, forward | Neither, forward | Earlier only, backward |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 4 | 0 | 0 | 0 | 4 | 1 |
| 1 | 2 | 0 | 0 | 0 | 2 | 0 |

The sole backward hit was the earlier mark in sw140b clip 13, row 5 click 4, paired with row 6 click 2. The other five had no backward hit. The forward difference is zero, against +16.67 points backward. Sw140b clip 11 supplies two pairs in opposite directions. Removing it leaves four forward misses. There is no date-deletion estimate. Even the most favorable assignment of all three rejected waveform cases cannot provide the required 20 pairs over five dates with at least five per direction.

### Second panel, exported estimates

The phase, cepstrum and autocorrelation columns cannot be scored on these gaps. Among 66,489 systematic rows in 2022–23, 953 were removed because the recording name occurred across groups. This guards against the shared timestamps in [#772](../current/ipiclock.md). All remaining arrival times were finite. There were 127 recordings on 34 dates and zero within-recording gaps at or below 10 ms. The closest positive interval was more than twice the upper limit. The replay prints the date inventory, including dates with no eligible pairs.

This is a coverage limit of this export. The workbook cannot establish that closer arrivals never occurred in its original audio. There is no evidence here for or against the direction of a per-click **annotation** error on new encounters.

### Evidence and replay

Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), S04, DSWP and CETI, project manifests. Mevorach et al. (2025), Project CETI and DSWP, S120 release 547f93d4. No separate data license assumed. No source material distributed. Use Python 3.14, NumPy 2.5.5, xlrd 2.0.2, SoundFile 0.13.1 and openpyxl 3.1.5. Set S04 to the external directory of [May worksheets and FLACs](../../SOURCES.md#s04-may-recordings) and IPI to [IPI_dataset.xlsx](../../SOURCES.md#s120-dominica-pulse-intervals).

Run from the project root. Both programs verify original source hashes. Add `--cases` to the first command for extra locators. Row numbers count the header as 1.

```sh
python3 -I experiments/pulse-rivals/run.py "$S04" "$IPI"
python3 -I experiments/pulse-rivals/check.py "$S04" "$IPI"
```

A separate rational-time pass compared each candidate against all surrounding marks and scanned waveform shifts individually. It recovered all six decisions and the 25.083 ms minimum in S120. OpenAI Codex wrote and ran both implementations. This checks calculations on common inputs. The recordings lie outside the parent's dates but overlap other exploratory work, including the May data used in the follow-up to [#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887). Treat both May dates as potentially a single encounter. No new discovery or change to translation progress.

**Next step.** Seek unresolved overlaps from at least five new dates with both per-click readings and blinded pulse assignments on a second synchronized receiver.
