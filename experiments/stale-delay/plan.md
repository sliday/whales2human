# Can reusing the last stereo delay make a natural pulse quieter?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory measurement study

[#1123](../../theories/failed/coda-1123.md) recovered planted pulses with a perfect alignment prior. On the same archive a real preceding arrival might come from elsewhere. A usable prior should win against both direct summation and a prior of the opposite sign, even when credit for small gains cannot erase a large loss elsewhere. This is an engineering test on natural transients. No role or event from [#914](../../theories/current/stereo-caller-label.md) is presumed correct.

## Recordings

Use all locally available cuts from [WhAM S07](../../SOURCES.md#s07-wham-clips), inclusive IDs 1258–1273, 1277–1284, 1336–1344, 1349–1352, 1396–1400 and 1414–1418. Verify each against [the stereo manifest](../stereo-caller-label.sha256) before scoring. These 47 previously studied cuts are a convenience sample from nominal sw061b, 2 March 2015. Hold all S01 and S19A views together. No training, unrelated dates or hidden test. Use native stereo at 120 kHz normalized to full scale.

## Time and energy

From sample zero, take complete blocks of 6,000 samples. Within each block use the earliest maximum of left squared plus right squared sample value. Retain peaks at least 12 times the block median of that same sum and strictly positive. Discard unless [−360,+360) about the peak is within the file, has no absolute sample ≥0.999 and both channels vary within [−120,+120). Use retained peaks in time order, comparing immediate neighbors only, with separations 40 through 450 ms inclusive. To avoid recounting a target, keep its first eligible occurrence by numeric file order then peak time, keyed by exact two-channel PCM in [−360,+360). Partial overlaps or displaced maxima can survive, so use a single date.

For a previous peak take 240 left samples [−120,+120) and shift the right cut by each integer d from −6 through 6. Demean each cut separately. Select maximum signed Pearson correlation, ties by smaller |d| then smaller d. Drop the pair before deduplication if a prior shifted right cut has zero variance or the maximum is below 0.6. This fixes the proposed shift before using the target. Selection of test peaks is retrospective. At the target compute the sum of squares of the sum of demeaned left and shifted right over the same 240 samples at d, 0 and −d. Drop any nonpositive sum of squares before deduplication.

For d and −d report 10 log10 energy ratio to zero lag. Give +1 for a gain ≥1 dB, −1 for ≤−1 dB and 0 otherwise. Primary score is mean utility over unique targets. A reliable prior must net at least 10 extra improvements per 100 over zero lag, beat the opposite sign, lose ≥1 dB on at most 5%, and keep positive utility when each file is omitted from the deduplicated table. Under 40 targets or 10 files leaves the contrast inconclusive. Otherwise retire a rule missing any condition. The score describes energy retention in waveform cuts. It need not measure detectability in colored noise.

## Audit

Run `python3 -I experiments/stale-delay/run.py` from the project root, passing the external S07 directory as the single argument and then repeat with `check.py`. Print eligible counts and misses by recording or date, and check the decisive score with a second calculation. Use deletion ranges for leverage, without treating correlated measurements as independent trials. No claim of hearing, intent, source identity or causal response. The purpose is to decide which measurements to trust before a listener test. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) describes the need for independently timed observations.
