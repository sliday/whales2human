# The published hidden-seed challenge and full-file review differ

[Plan](id-maskpolicy-plan.md) · [counts and dates](id-maskpolicy-counts.txt) · [natural queries](id-maskpolicy-natural.csv) · [masked targets](id-maskpolicy-targets.csv) · [whole-file trials](id-maskpolicy-trials.csv)

**All four published masked waveform acceptances occurred with just one
link left.** The offline prototype abstains below two links. Consequently
its zero retained masked offers here mostly reflect an eligibility rule.
The published stress tests deliberately allow that harder singleton
choice and lock the original threshold. Their numerical results stand.

| Panel and query | Represented | 2→1 | Published timing / retained | ≥2 left | Actual timing / retained | Natural hits / retained |
|---|---:|---:|---:|---:|---:|---:|
| Transfer 384 |286|220|33 / 0|66|10 / 0|120 / 120|
| Transfer 705 |295|227|30 / 2|68|9 / 0|150 / 150|
| Interior 384 |99|74|6 / 1|25|4 / 0|38 / 38|
| Interior 705 |128|128|10 / 1|0|0 / 0|55 / 59|

[Forward #2327](https://github.com/DenisSergeevitch/whales2human/pull/2327)
and [reverse #2330](https://github.com/DenisSergeevitch/whales2human/pull/2330)
use the same recordings. Every unmodified score and decision matched.
The 705 transfer masked errors were both on Oct 30, 2019. Both interior
masked errors occurred on Nov 1, including the 0.874735 forward call.
On natural calls the four reverse interior errors among 67 outside
queries remain. No masked evaluation can replace natural outsider tests.

## Mechanism

Deleting an accepted early A track before linking left exactly the
same surviving lag map as deleting its link afterwards in all 114
trials. Its partner was unique. Other A candidates rank B independently
and the final uniqueness check drops shared partners. This equivalence
does not extend to deleting an unlinked track that shared a partner.
The two-link minimum alone eliminated all four errors. Reapplying
the file budget made no further change to removed-track acceptances.

Each trial removes one track from one early block, keeps all later
queries, recomputes all links and retains floor(half) timing offers
over the file. The same trial serves every query of the removed track
in that block. The number retained changed in 110/114 trials. Across
other blocks in the same files 80 correct decisions disappeared and
77 appeared. Four wrong calls appeared, counted as dependent trial-query
changes. Two different removals in a two-seed block both disable the
whole block. Do not treat these changes as independent errors.

## Local engineering check

The reference run used unmodified wave_review.py and lag_review.py,
pinned by SHA-256 in the local harness. For reverse calls it cropped
the 705 origin in memory by the recorded offset minus 51 seconds and
used aligned 384 samples with zero additional offset. No interpolation.
Outputs restore original file coordinates. All files passed validation.
Only multi-link queries enter comparisons. Originally unsupported blocks
cannot add offers under these removals. The method is offline and the
automatic labels do not establish physical source or individual identity.

## Independent public replay

The [independent replay](id_maskpolicy_replay.py) uses the committed
#1631 link routine, integer timing residuals and sliding waveform
sums. It requires no prototype, other checkout or reference decisions.
The full natural, target and trial CSVs and counts matched the separate
prototype run byte for byte. The [four collateral error changes](id-maskpolicy-changes.csv)
cover **two distinct natural outsiders**, each admitted twice under
different deletions that disable the same neighboring block.

* Oct 30, AMAR384 100618Z, removal in block 1 admitted sample 883377
  in block 2 with hint 6 for track 4.
* Nov 1, AMAR705 205956Z, removal in block 2 admitted sample 7739348
  in block 7 with hint 0 for track 3.

Use the [#1600 input instructions](id-twoarrays-replay.md) for dual-audio
and [#1631 extension](id-lagtag.md) for dual-interior and twoarrays-interior
under ../inputs. Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
The script checks the [track digests](id-weakreverse-hashes.txt) for all 132 track inventories and hashes the FLACs used
for scoring. With NumPy 2.3.5, SciPy 1.17.1 and SoundFile 0.13.1 run

```sh
out=$(mktemp -d)
python3 -IB experiments/id_maskpolicy_replay.py ../inputs "$out" > "$out/counts.txt"
diff -u experiments/id-maskpolicy-counts.txt "$out/counts.txt"
```

The optional local prototype comparison used wave_review.py SHA-256
`cfa72f6773224209b79602d5d028912c429d7bc0d16fb2980ca78c864781a769`
and lag_review.py SHA-256
`f6a690056a81e87d6492afefa079b46a0ef33f3c2bf0f348f2383b50eb1e009c`.
