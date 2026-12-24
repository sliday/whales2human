# T01 · Can recipient phase be known at the coda onset?

2026-12-23 · @SeiOkami with OpenAI Codex · exploratory, signal-aligned label audit

## Question and closest result

At an annotated outside-voice coda onset on an S06 instrumented deployment, does the recipient's published full-record dive phase equal the phase recoverable from sensor samples strictly before that onset? This is an audit of a prospective state covariate, not a test that the sound caused or predicted a response. The closest result is #1632 (the S06 behaviour-label card): at 1,097 cuts every ten minutes, full-record phase disagreed with the prefix-only label at the cut 10.8% overall, including 24% of descent and 66% of ascent labels. This test aligns the comparison to already studied S19A coda onsets; the distinguishing observation is a phase category present in hindsight but unavailable from the pre-onset prefix.

## Data, roles, and scope

Reuse the pinned S19A retag table (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) and the 17 staged S06 v2 files whose individual SHA-256 values are the matching entries in [`behaviour-labels/inputs.sha256`](behaviour-labels/inputs.sha256) (manifest SHA-256 `81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f`). Include each S19A row with `Focal == 0` and a matching S06 tag file; the putative outside voice is the coda and the instrumented wearer is the possible recipient. These are local retrospective labels, not verified individual identities or received arrivals. All dates are spent and exploratory. Keep all simultaneous tags on a date together; report per event and equal-date and equal-encounter summaries, with dates at most three days apart joined as in `behaviour-labels/labels.py` (14 dates, 11 encounters in the label inventory). S06 is Jacobs et al. v2 under CC BY 4.0; S19A attribution and reuse terms follow SOURCES.md. Publish only permitted derived counts.

## Frozen comparison

Use the S19A `TsTo` value as its coda onset in seconds from the recording start. For each matching event, let `q = floor(TsTo)` be the absolute recorder-second cut and `k = q - on_whale_s`, the elapsed whole second since the recorded attachment bound. Exclude and count separately rows with no matching pinned sensor file, non-finite onset, onset before `on_whale_s`, onset at/after `off_whale_s`, `k < 1`, or unavailable sensor samples. The paired unit is one eligible S19A event; retain exact duplicate onsets as separate annotated events and cluster summaries by date/encounter. Compare the full-record `phase[k-1]` with `known_at(S06, tag, q)['phase'][k-1]`, using the five project phase names (surface, shallow, descent, bottom, ascent). Sensor arrays in `labels.py` begin at `on_whale_s`; the prefix includes their samples with indices `< k × fs`, so the compared second ends strictly before the onset. Do not use `tag_position` or future S19A fields to choose rows.

Primary metric: mismatch count / eligible events, with the five-by-five transition table, per-date counts/rates, equal-date and equal-encounter mean mismatch rates, and all exclusions. No hypothesis test or threshold search. Decision: any mismatches establish that full-record phase is not a valid prospective covariate for those signal times; zero mismatches means no look-ahead mismatch was detected in this event sample. Failure/inconclusive: too few eligible events or fewer than five represented encounters; report coverage and stop without response inference. The rival is that phase labels describe retrospective movement accurately and any mismatch may reflect short boundary ambiguity, while the recipient's movement could already be underway before the coda.

## Replay and limits

After Draft clearance, run `python -I experiments/recipient-phase/score.py "$D/S06" "$D/retag.csv"` and independently recount event rows and the transition table from source locators with a separate implementation. No outcome score, model, biological replication, direct-path claim, hearing claim, or causal inference is planned. A stronger response test needs verified arrival times and continuous recipient movement plus pre-signal context.

## Pinned S06 files used

See `experiments/behaviour-labels/inputs.sha256`; use only these listed files (hashes copied from that manifest):

```text
sw14_106aprh10.mat 22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c
sw14_106bprh10.mat 88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae
sw14_114bprh10.mat f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6
sw14_119aprh10.mat 1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48
sw14_119bprh10.mat 782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e
sw15_061bprh10.mat 3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861
sw15_078aprh10.mat d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c
sw15_078bprh10.mat d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef
sw15_078cprh10.mat 88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704
sw15_085aprh10.mat 4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc
sw15_090aprh10.mat 3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371
sw15_090bprh10.mat 277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8
sw15_097aprh10.mat 10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5
sw15_100bprh10.mat 4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b
sw16_103aprh10.mat 5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d
sw16_115bprh10.mat e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274
sw16_134aprh13.mat c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6
```

### 2026-12-23 clarification: pinned digest and encounter weighting

The frozen plan line for `sw15_097aprh10.mat` had an accidental trailing `b`, giving a 65-character string. The corrected 64-digit pin is `10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5`, matching `experiments/behaviour-labels/inputs.sha256` and the staged file. This is a transcription correction only; it does not alter an input or analysis choice.

For clarity, the primary equal-encounter summary pools event rows within each encounter before averaging the 11 encounter rates: `0.424325`. A separate date-weighted summary first averages date rates within each encounter and then averages the encounters: `0.439887`. The event-weighted pooled rate remains `468/2,133 = 0.219409`, and the equal-date rate remains `0.451508`.


### 2026-12-24 review correction: restore four matching deployments

[Review #1928](https://github.com/DenisSergeevitch/whales2human/pull/1928#pullrequestreview-6488394663) found that we treated the original 17 staged files as the input inventory. Four matching S06 v2 files already had pins in [the behaviour-label manifest](behaviour-labels/inputs.sha256) but were absent from the staged directory and the original plan list. Both programs used presence in that directory as an eligibility check, so both dropped the same 180 S19A rows. This was an input staging omission. No phase or movement criterion excluded those records. The correction restores `sw15_091a` (63 rows), `sw15_091b` (74), `sw15_100a` (22), and `sw16_133a` (21) under the existing matching-tag rule. Both replays now require all manifest-matched files with `Focal == 0` rows, 21 files for this CSV, and print the original, restored and corrected counts. The attachment bounds, second being compared, phase calculation and grouping rules are the same.

The [behaviour-label table](behaviour-labels/README.md#where-the-tag-moved-on-the-whale) describes limitations after a tag has moved. Report `moved`, `ok` and `unknown` separately, joining its half-open bouts at the last completed second `floor(TsTo) - 1`. These retrospective position labels describe the audit strata. They play no role in event inclusion or the prefix calculation.

The full-record rules already use later samples. This audit measures the size and types of the resulting look-ahead at annotated coda times. The original any-mismatch criterion could demonstrate a counterexample to availability, but any expected boundary mismatch would meet it. It supplied no failure criterion for a hypothesis about communication. The matched rows do not demonstrate reception or a listener response.
