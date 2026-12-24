# T-1892 · Linear interpolation reproduced none of 461,842 click depths to a micrometre

[#1892](https://github.com/DenisSergeevitch/whales2human/pull/1892) · [First plan commit](https://github.com/weals-theater/whales2human/blob/c64ca97332e2f10fe8bb50309b375734c42a1236/experiments/pressure-decimals/plan.md)

**Interpolation matched zero of 461,842 click depths to a micrometre. The previous sample and interpolation one sample earlier each matched one row, nearest rounding none.**

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory
[plan](../../experiments/pressure-decimals/plan.md) · [related work #488](https://github.com/DenisSergeevitch/whales2human/pull/488) · [S06](../../SOURCES.md#s06-depth-and-posture) · [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)

**Retire the precise lookup rule.** [#488](../current/coda-clock.md) found small depth
errors at nominal times even on a clock with a skip. If the click
export simply interpolated these pressure samples, its many printed
decimals might expose the operation. A micrometre tests arithmetic
identity. It is far below any physical precision we assume.

For each elapsed time t, interpolate between samples bracketing 10t
on the same deployment. Keep the click times as printed even on
091a. We are checking how a file was built. A behavioral comparison
would require the [clock correction](next-click.md#a-clock-that-is-11-seconds-off).
Of 512,475 export records, 1,746 were outside the window or invalid
and another 48,887 lacked a finite pressure bracket changing by
at least 1 cm. All 21 tags supplied at least 100 retained records.
The target required 90% matches and a 50 percentage point lead
on at least 80% of tags after weighting. The pass fraction was zero
on each of 13 dates and after every omission of one of 11 groups.

| Date | Deployment and number of scored records |
|---|---|
| 2014-04-16 | 106a 21,305 and 106b 24,019 |
| 2014-04-24 | 114a 23,079 and 114b 27,909 |
| 2014-04-29 | 119a 31,752 and 119b 20,720 |
| 2015-03-02 | 061b 20,442 |
| 2015-03-19 | 078a 29,862, 078b 10,554 and 078c 26,826 |
| 2015-03-26 | 085a 20,131 |
| 2015-03-31 | 090a 25,535 and 090b 23,184 |
| 2015-04-01 | 091a 23,456 and 091b 22,537 |
| 2015-04-07 | 097a 23,430 |
| 2015-04-10 | 100a 9,945 and 100b 25,813 |
| 2016-04-12 | 103a 21,424 |
| 2016-04-24 | 115b 4,104 |
| 2016-05-12 | 133a 25,815 |

The single hits came from 078c for the previous sample and 114b for
earlier interpolation. On **091a all four rules missed all 23,456 rows**.

### Added after seeing the zero

Could a constant pressure offset obscure a close fit? For each method
and tag add the median signed residual (printed minus fitted) from the
earliest half of eligible rows, rounded down in count. Evaluate on
the remaining rows. These halves are a drift check on reused data.

| Rule | Mean of tag median absolute errors (m), grouped | Within 1 cm, grouped |
|---|---:|---:|
| Interpolate | 0.2871 | 4.50% |
| Previous | 0.2787 | 5.51% |
| Nearest | 0.2880 | 4.35% |
| Interpolate 0.1 s earlier | 0.2753 | 6.69% |

On 091a the corresponding errors were 0.0494, 0.0341, 0.0501 and
0.0298 m. Thus even a close fit can be ambiguous. Calibration,
filtering, rounding and a common earlier source for both exports
remain possible. The two depth products cannot certify one another's
independence or provide a new acoustic clock.

A date keeps all its tags. Average the available date results within
31 March and 1 April 2015, and within 7 and 10 April 2015. Each
remaining date counts as one group. No group was reserved. The
ranges above omit one group at a time. They describe sensitivity,
with possible repeated individuals even across groups.

## Replay from the repository root

Use Python 3.11 or newer with NumPy and SciPy (tested with 2.5.5
and 1.18.1). Set `D` to a directory outside the checkout with
the following inputs from the linked source records.

- `S06/<tag>prh10.mat` for the 21 deployments in the plan
- `S429C/clall.txt`

Use the full deployment name, for example `S06/sw14_106aprh10.mat`.
All scripts check input hashes including the
[attachment table](../../experiments/behaviour-labels/deployments.csv).
The plan gives every tag and the rules for skips and incomplete windows.

```sh
python3 -IB experiments/pressure-decimals/run.py "$D"
python3 -IB experiments/pressure-decimals/check.py "$D"
python3 -IB experiments/pressure-decimals/extra.py "$D"
```

Codex wrote the analysis and the second calculation. An independent interpolation using NumPy and a grid search for the sample brackets reproduced all four hit counts on each tag.
Both use the same source files, attachment rules and group summaries.
The third command is the post hoc check described above.
The next test needs new evidence. Obtain the original pressure lookup code or a sensor stream independent of the click export.

Jacobs et al. and the Dominica Sperm Whale Project, S06 v2 (2024), CC BY 4.0, with attachment estimates by @yesetsissenov in #1632. Tiago A. Marques and the original tag teams, S429C supplement f35af43, no separate license identified.
No original rows or traces are included.
