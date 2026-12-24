# The strict references cannot be timed against one another

The [planned audit](id-audiotimebias-plan.md) found **zero** earlier
reference pairs with a recoverable common clock in the screened #2539
comparisons. Different received levels are only one possible recording
effect. Even the level-matched subset cannot test drift within a file.

| Panel | Trials | Earlier pairs | Trials within 3 dB | Pairs within 3 dB | Timed pairs |
|---|---:|---:|---:|---:|---:|
| Audiolink |2,656|279|706|87|0|
| Audioassignment |485|74|17|5|0|

Pairs count distinct unordered earlier clips. The 3 dB rule here
applies only to the earlier pair. Audioassignment required the later
pair to pass too for its eight matched quartets. The two panels overlap.
See [date counts](id-audiotimebias-support.csv). Positive-control
columns are repeated for each panel and should be counted once per date.

## Why the clock fails

* All 362 early [S07](../SOURCES.md#s07-wham-clips) WAV files have
  only format and audio chunks, mono 44.1 kHz 16-bit PCM. That gives
  sample spacing but no original recorder ID, session start or gain log.
  [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas and
  [S24G](../SOURCES.md#s24g-identity-cues) supply dates without onset
  or source recording fields. The [index control](id-clip-index-control.md)
  cannot supply elapsed time.
* Of 219 timed S01 dialogue recording IDs, 214 appear literally
  in [S19A](../SOURCES.md#s19a-retagged-deployment). All 219 have
  deployment prefixes represented in 2014–16. None of the 229 retained
  2005 clips' S01 coda numbers occur in that retagged archive. Five
  unmatched file IDs supply no verified link to 2005.
* All 116 pcmshort links reproduce equal variable samples and
  consistent offsets in 263 components including singletons. Paths
  through unlabelled or excluded clips do not connect any eligible
  earlier pair. Component separation already blocks direct matches.
  In the retained bank 64 different-label pairs share a component.
  Recombining individually eligible references for the same query
  and labels yields 100 otherwise compatible triples with 12 such
  pairs across three earlier dates. These overlap by construction
  or via bridges. They cannot provide an independent near versus
  far comparison and received no prediction scores.

A disconnected pair may still be adjacent in the original file.
Recorder or distance changes remain unresolved. The necessary addition
is a mapping to original recording, channel, sample offset and gain
history for nonoverlapping excerpts. No acoustic label establishes
which animal emitted the sound.

## Reproduction

[Code](id_audiotimebias.py) verifies the inputs from the Dominica
Sperm Whale Project, Sharma et al., Gero et al., Paradise et al. and
Assayag et al. Local derived inputs include #2534 components, #2144
anchors, pcmshort, audioscreen, audiolink and audioassignment.
Only aggregate counts are saved. Use NumPy and openpyxl. In addition to [the main inputs](id-audiolink.md#scope-and-replay), put [PCM runs](https://github.com/alitsvin/whales2human/blob/99ebd0950dad7553d05e803e666a3c005c41f58c/experiments/id-pcmshort-all.csv) in `../inputs/`. Under that directory supply `S01/sperm-whale-dialogues.csv`, [S19A](../SOURCES.md#s19a-retagged-deployment) at `S19A/dswp-2014-2016-retagged-maor-2025.csv` and [S24G](../SOURCES.md#s24g-identity-cues) at `S24G/gero2016_identity_cues_ici.xlsx`.

```sh
python3 -IB experiments/id_audiotimebias.py ../inputs
```
