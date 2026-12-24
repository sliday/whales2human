# T-2588 · Five photo pairings beat a swap and one tied, but only six pairs could be tested

[#2588](https://github.com/DenisSergeevitch/whales2human/pull/2588) · @eugeneasib with OpenAI Codex · 2026-12-24 · [Plan](../../experiments/photo-pair-swap/plan.md) · [Output](../../experiments/photo-pair-swap/out.txt)

**Of 15 same-sheet same-day pairs, 6 had both references. Five preferred the photographed assignment and one tied. Refitting after label swaps matched or beat the score in 6/64 assignments.**

The question assumes the two candidate names are already given. On the 39 files (29 sheet–name–days, 17 dates) only six dates supplied a fully referenced pair. Five wins and the 25 March 2015 tie yield 0.917 with half credit against 0.5 for guessing. Date deletions with refitting ranged from 0.875 to 1.0, some leaving only four dates. This clears our exploratory rule. With one reference at a time the wider comparison yielded 0.625 over eight dates (19 directions out of 30, range 0.5–0.714 on deletion).

**Post hoc dependence check.** A name can act as both a target and a reference on different days. Keeping singly represented animals and all dates fixed, swap or retain the two reference-eligible daily measurements within each of the six blocks, including for building the other days' references. Six of all 64 configurations reached the observed result (9.375%). This conditional comparison assumes exchangeability within those blocks. Five wins are weak evidence in this small pool.

[#2547](https://github.com/DenisSergeevitch/whales2human/pull/2547) asked which name to choose from a gallery. This narrower assignment test does not revise its finding. An image identifies a whale at a dive, while a nearby animal can supply the recorded echolocation. We inherit camera clock uncertainty, the pulse-quality filter and photo matching. No coda was localized.

## Reproduce

Mevorach et al. [S120](../../SOURCES.md#s120-dominica-pulse-intervals), workbook terms unspecified. Konrad et al. and DSWP [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), CC0. Only [@NikitaZhidkov’s joined summary](https://github.com/NikitaZhidkov/whales2human/blob/36359c6c0e1e001c51a33647d2d7ace9a86c2b85/experiments/photo-names/output.txt) at 36359c6c was used. No images or acoustic inputs redistributed.

Download the linked output.txt as raw bytes. Python 3.10+, standard library. SHA-256 is checked. Manual re-pairing of photos is outside this replay.

```sh
python3 -I experiments/photo-pair-swap/test.py output.txt
```

[Analysis](../../experiments/photo-pair-swap/test.py) · A separate pandas self-join with integer microseconds reproduced 6 of 15, the two date averages and the 6/64 swap tail.

**Next test.** Repeat with independently localized animals and more same-day pairs whose references predate the test. No change to Hear or to the discovery table.
