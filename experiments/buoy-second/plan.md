# Do impulses repeat at a fixed fraction of a recorder second?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory measurement study

[#1152](../../theories/current/adeon-onsets.md) flags active sounders at JAX, VAC and HAT and explicitly leaves the JAX example uncertain. A narrow peak at fixed recorder phase over minutes at flagged sites, exceeding the same test at other sites, would justify an instrument veto. A slowly varying animal rhythm can look periodic over short runs but should often lose absolute phase. No claim that any particular instrument must ping at 1 Hz. Test only that falsifiable contamination mechanism.

## Previously used sample

Use the eleven [SAON](../../SOURCES.md#saon-adeon-onsets) four-channel 16 kHz FLACs kept locally from the [original inventory](../adeon-onsets/files.csv), confirmed with [original hashes](../adeon-onsets/audio.sha256). Use the following exact file stems with .flac appended.

- Flagged JAX and VAC on five dates, AMAR495.20200929T224101Z, AMAR495.20201211T044101Z, AMAR510.20190328T134139Z, AMAR510.20190524T234139Z, AMAR510.20200413T024211Z.
- Comparison BLE and WIL on five dates, AMAR384.20181208T210618Z, AMAR384.20191028T180618Z, AMAR384.20191028T184618Z, AMAR504.20190715T155454Z, AMAR705.20200322T043958Z, AMAR705.20200706T055956Z.

Selection reflects local retention after the original audit, including noteworthy clips and a failed calibration site. This is an exploratory recorder test with no untouched dates. A clock origin can differ between files. Do not merge files. No synthetic absolute UTC precision or animal attribution.

## One prediction per second

Use [10,190) seconds from sample zero, abstain for a shorter file. Split into consecutive native seconds. Difference each channel once inside each second, form the sum of squared differences over channels, and pick the earliest maximum at the later sample of the difference. In an all-tied second use sample 1. Use exactly one such peak per second, regardless of amplitude. Retain its index 1 through 15999. In seconds 10–69 train a phase on the 100-bin circle (integer division by 160). Choose the bin with the largest combined count in itself and its immediate neighbors, ties by lowest center bin. No future updates.

In seconds 70–189 measure the fraction of peaks within one bin of that center, wrapping. The uniform reference is 3%. For a drift decoy move the center one bin later each second starting with +1 in second 70. A file is flagged for clock contamination if the fixed gate captures at least 20% of evaluation peaks and beats the drift gate by at least 10 percentage points. This demands repetition in at least 24 separate seconds. Use one vote per date by averaging file hit indicators within date. Require at least three contributing dates per group, flagged-site hit fraction ≥0.60, comparison fraction ≤0.20, and higher flagged-site fraction under each date omission. Otherwise retire the specified marker if coverage suffices. Even passing this screen needs instrument logs and overlap with the specific scored arrivals. Other periods and low-level interference are outside the test.

## Audit

Run `python3 -I experiments/buoy-second/run.py` from the project root, passing the external FLAC directory as the single argument and then repeat with `check.py`. Print eligible counts and misses by recording or date, and check the decisive score with a second calculation. Use deletion ranges for leverage, without treating correlated measurements as independent trials. No claim of hearing, intent, source identity or causal response. The purpose is to decide which measurements to trust before a listener test. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) describes the need for independently timed observations.
