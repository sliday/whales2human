# Do later recordings show the same bias toward the first of two close clicks?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory transfer audit

[#1884](https://github.com/DenisSergeevitch/whales2human/pull/1884) saw nine earlier-only matches and no later-only ones on S19A. No dates are shared here. A detector favoring a second arrival inside the first click should repeat the direction across readings. A search that merely looks forward can produce this by construction. Reverse the audio search to expose that risk, and independently examine three estimates from a different archive. [#628](../../theories/failed/marker-crossing.md) motivates the separation and tolerance. No estimate here is a blinded direct-path label.

### Opposite-role audio

Use [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al., DSWP and CETI. Take every first sheet of the 27 May cuts in [the manifest](../inputs.sha256). Verify bytes before reading. Exclude sw140b 19, 21 and 26 as overlapping views. Keep a cut separate from all other clocks. Both sw140 tags belong to 20 May 2018, sw143a to 23 May 2018. Keep both dates together for any encounter claim. Never transfer an animal identity. As a further screen discard the later file's row for every pair on different tags that day with equal click count and all corresponding gaps differing by strictly less than 2 ms. Compare all valid rows before filtering binary roles, using file stem order then worksheet row. No within-tag deduplication across cuts is inferred.

For this screen and the analysis read column A as integer click count 2–40, column B as local Focal and all nonblank cells from column E onward as times in seconds since cut start. Require the listed number of finite strictly increasing times. Take decimal representations of numeric cells, with no clock offset or correction. Include only Focal equal to 0 or 1 in the scored sequences. Ignore the single IPI value in column D, which is a series field. Neither a blank label nor a missing mark demonstrates silence.

Check each [S04 FLAC hash](../may-audio.sha256), native mono 60 kHz. Within each cut use all remaining opposite-role pairs with mark separation greater than 2 and at most 10 ms. Require no third mark within 10 ms inclusive of either, using all structurally valid rows including blank roles and excluded cross-tag copies for the veto. This also ensures mutual nearest neighbors. No substitute if a measurement fails.

For each mark center on its time rounded to the nearest native sample, ties to even. Require the full [−630,+630) interval in samples, no absolute value ≥0.999 of full scale there, and positive variance in [−30,+30). Take the first absolute-correlation peak by maximizing the absolute dot product of this mean-subtracted 60-sample template and the corresponding mean-subtracted cut shifted by d, for integer d from 121 through 600. Here use the global maximum, ties to smallest d. Do not normalize by candidate energy. Repeat with shifts −d as a control, keeping the same cases. A zero maximum in either direction at either mark excludes the pair. These are lags of waveform resemblance. Pulses from other directions and multipath can dominate them.

### Separate estimator panel

In [S120](../../SOURCES.md#s120-dominica-pulse-intervals), Mevorach et al., use IPI_dataset.xlsx at revision 547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c, SHA-256 8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e. Read all sheets and dates. Take every 2022 and 2023 systematic recording. Group by sheet, calendar date, protocol and trimmed Name. Remove a name if it appears in multiple such groups anywhere in the workbook, including first-click samples, because [#772](../../theories/current/ipiclock.md) found repeated times. Never join clips or protocols. Print all included dates. Sort finite TOA values in seconds as stored by decimal value, retaining ties as competing marks. No Focal assignment exists. Keep neighboring times with the same separation and no-third rule, regardless of role. Compare phase (primary), cepstrum and autocorrelation in ms on a shared subset requiring all six readings positive and finite. Blank and nonnumeric values are missing. Report exclusions and the minimum positive separation in the panel even if none qualify. These measurements share the signal and cannot validate one another as independent sensors.

### Decision

For every reading score 1 if within 0.10 ms inclusive of the same pair separation, else 0. Tabulate earlier-only, later-only, both and neither by date. Subtract later hit rate from earlier within date then use equal dates, keeping the two panels separate. For May also split by earlier Focal. The parent requires 20 pairs on five dates with five of each earlier role, date gain ≥0.10, positive role-specific effects and positive effect under each date deletion. May cannot meet the date rule. If the backward search reverses the sign, flag sensitivity to search direction. S120 cannot meet the role rule. For a role-free generalization require 20 complete pairs on five dates, at least +0.10 for phase, positive date deletions for phase and both other estimates positive overall. With support, a nonpositive phase effect rejects the role-free prediction. Otherwise leave it open. Neither panel can settle the original annotation mechanism on its own.

### Custody and replay

The input schemas, related scores and some May waveform measurements were known. Neither comparison below has been fitted or tuned on these outcomes. These dates are outside the parent's 2014–16 sample. They have been used elsewhere, including work on May clicks, and overlap other transfer checks including [#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887) on S04. They are neither a blinded sample nor evidence independent of those other checks. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) describes missing synchronized observations. Treat the task as retrospective measurement validation. No claim of caller identity, hearing, behavior or translation.

Run from the project root with external input locations. Report contributing dates, losses and sensitivity to removing a date where defined. A second implementation will recount the decisive contrasts. Preserve failures and abstain where evidence is missing.

```sh
python3 -I experiments/pulse-rivals/run.py "$S04" "$IPI"
python3 -I experiments/pulse-rivals/check.py "$S04" "$IPI"
```
