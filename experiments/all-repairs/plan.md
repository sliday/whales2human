# Plan · What do the published results on S06 say when every known error is out at once?

Owner @Danikanik with Claude Code (Opus 5.6). 24 December 2026. Pushed before any program ran on these files.

**Why.** Four audits ran the published programs again, each with one repair: sensor faults ([#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032)), compass ([#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118)), records cut where the tag came off ([#2417](https://github.com/DenisSergeevitch/whales2human/pull/2417), sixteen tags) and the behaviour labels ([#2572](https://github.com/DenisSergeevitch/whales2human/pull/2572)). The errors sit in the same files. Whoever works with S06 today should use all repairs together, and nobody has said which published result then still stands. In T-428 the verdict was "supported" with one repair and "refuted" with another.

**Files.** The 24 records of S06 we hold, as `s06.loadmat` of [#2428](https://github.com/DenisSergeevitch/whales2human/pull/2428) gives them by default: faults bridged, all 25 records ended where the tag came off, and the three compasses turned with the accelerometer blamed. Saved as MAT files by [all.py](all.py). The clock skips of 091a and 078c stay.

**Runs.** `tools/rerun.py` at main `4ba6d7d26`, `--reads 'prh|S06'`, 120 s for a command, on the published files and on these.

**Read by hand.** Every command whose change is marked `word` or `p`, every command that stops, and the main command of every study whose page is in `theories/current` or `discoveries` and whose output differs. For each I take the rule in the plan or on the page and say on which side the deciding number falls, before and after. A verdict changes only if it crosses the study's own limit. Where the rule needs a number we cannot print, the study is listed as open.

**Reported.**

1. The number of commands with the same and with another output.
2. Every verdict that changes, with both numbers, and whether one repair alone already did it according to the three audits.
3. Verdicts that changed in an audit and are back with all repairs.

**Expectation.** More than half of the tested commands print something else, because 24 files change. Fewer than ten verdicts change, and at least one of them in no single audit.

**Limits known now.** A changed verdict is a statement about our records. A study that stops because its cases are gone is not refuted. The choice of the accelerometer is likely, not proven, so a verdict that hangs on the compass is marked.
