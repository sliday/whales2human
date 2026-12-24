# Recorded energy after a click retains its stereo delay on one tag

T-2345 · 2026-12-23 · @SeiOkami with OpenAI Codex · exploratory · [PR #2345](https://github.com/DenisSergeevitch/whales2human/pull/2345) · [Plan before scoring](https://github.com/SeiOkami/whales2human/blob/a6e170fd87afc93d5b298c4c9b43d2c5db45d734/experiments/stereo-tail-steering/plan.md)

Across six chunks from one previously examined deployment, energy in the 10–50 ms after a marked click favored its stereo delay over a different earlier delay by **+0.256** after subtracting the matched pre-click contrast. The pre-only change was **−0.024** on the same scale. The early interval contributed more of the effect (+0.439 from 10–30 ms, +0.073 from 30–50 ms). This is an acoustic property of the released tag samples. The two channels cannot establish which source produced the tail or whether another whale heard it.

## What was compared

Take an isolated marked click on the tag clock. Estimate the current delay in a fixed 2 ms window and the competing delay from the nearest eligible earlier mark in another coda of the same chunk, separated in measured lag by at least 8 µs. On the same samples, compare normalized coherent power aligned to the current delay with coherent power aligned to the competing delay. Subtract this steering difference in the mirrored pre-click window. Measure each 2 ms block on its own to keep the marked pulse out of the short-time spectra of the later windows. The paired pre-click control addresses persistent stereo differences. A common scalar gain cannot change the normalized power contrast on identical stereo content. The observed carryover could reflect reverberation, recorder ringdown, another arrival with similar delay or a mixture.

[#1879](floor-dip.md) compared total background power after strong and weak clicks. [#1483](../failed/coda-1483.md) used mono tail energy to infer mark order. [#914](stereo-caller-label.md) measured directions of annotated codas from this date. The present comparison uses the direction-sensitive component of unmarked tail energy and a competing local delay.

## Coverage and comparisons

All 219 [S07](../../SOURCES.md#s07-wham-clips) checksums and the [S19A](../../SOURCES.md#s19a-retagged-deployment) checksum matched. Align 218 mapped crops on sw061b, 2 March 2015, by exact stereo PCM. All 71 candidate overlaps yielded unique offsets, all within the same REC chunk. The graph had 148 components, zero conflicting offsets and zero eligible centers collapsed after other screens. One WAV has no inferred annotation join. The S01, S06 and companion-tag material for this date represent overlapping evidence. They contribute no additional encounter. Crop dates and the clock are inferred via [#748](caller-audio.md#which-public-audio-can-be-joined-to-labels).

The nominal screen excluded 16 marks of incomplete mapped codas, 484 marks with a nearby known mark, 12 rail-limited windows, 251 with unreliable or ambiguous delay and 156 without an eligible alternate. A further three scored marks in two codas missed the five-coda floor for their REC group. The six supported groups contain 388 marks in 130 codas and 96 overlap components. The annotation flags mark 267 clicks as focal and 121 as nonfocal. These are local catalogue labels. Source identities and tag-to-ear paths remain uncertain for both groups. Three chunks produced no scored cases.

| REC suffix | Marks | Codas | 10–50 ms contrast | Pre-only change | Nonpositive codas |
| --- | ---: | ---: | ---: | ---: | ---: |
| 124 | 115 | 39 | +0.297 | +0.000 | 6 |
| 3872 | 85 | 32 | +0.226 | −0.007 | 7 |
| 4333 | 13 | 6 | +0.051 | −0.049 | 2 |
| 513 | 55 | 17 | +0.291 | −0.123 | 3 |
| 7071 | 50 | 14 | +0.488 | +0.035 | 0 |
| 7223 | 70 | 22 | +0.182 | +0.002 | 4 |
| Equal weight by supported REC | 388 | 130 | **+0.256** | **−0.024** | **22** |
| 629, below the coda floor | 3 | 2 | −0.210 | −0.221 | 1 |

The post-click contrast passed the +0.05 floor and exceeded the absolute pre-only drift. It stayed +0.209 to +0.297 when omitting one supported chunk. Removing all its overlap components gave the same range because none crossed a REC boundary. Without the largest chunk, 124, the estimate was +0.248. The ordinary post/pre total band energy contrast was +17.60 dB, which does not distinguish the steering delays. Twenty-two supported codas had nonpositive steering contrasts. The strongest observed reversal was −0.791 for the one eligible mark of the coda joined to clip 1224. The late contrast alone was −0.043 in chunk 4333.

Moving all mark centers 30 frames earlier or later gave +0.347 and +0.305. The numbers of supported codas shifted to 140 and 117, across six and five chunks, so similarity in verdict does not imply exact alignment or case-level stability. Chunk omissions and clock perturbations are within one encounter. They do not give a population confidence interval.

## Replay and scope

Use Python 3.11.9 and NumPy 1.26.4. Get `1204.wav`–`1422.wav` from the pinned [WhAM S07 release](../../SOURCES.md#s07-wham-clips) by Orr Paradise and colleagues (DSWP audio, CC BY 4.0). Get Assayag, Gero, Paradise and Diamant’s pinned [S19A CSV](../../SOURCES.md#s19a-retagged-deployment) (DSWP, separate table terms unverified, link only). Set `S07` to that external WAV directory and `S19A` to that CSV. No source data are included in this contribution.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -X utf8 experiments/stereo-tail-steering/run.py "$S07" "$S19A"
python -I -X utf8 experiments/stereo-tail-steering/check.py "$S07" "$S19A"
```

Expect `lead`, 388 anchors in 130 supported codas, nominal D ≈ 0.255888168 and pre-only drift ≈ −0.023666798. Supply `--audit` and an external JSON output path to the scorer to recover every case and identify all 22 nonpositive supported codas. The synthetic delayed-copy and scalar-gain contrasts were +3.257 and 0.000, and the anchor recovered the synthetic +8.25 µs delay. The checker used packed-frame overlap comparisons, separately computed sample addresses and direct complex sums to verify the primary scorer’s exact cases, rival choices and counts, with per-anchor and grouped values agreeing within 10⁻⁹. During implementation both commands initially raised JSON serialization errors for NumPy-derived counter values. Converting these to Python integers resolved output without changing scoring rules.

A tail at a similar apparent stereo delay could complicate separation of a later click from another source. The measurement gives no fraction of masked clicks, no sound path to a listener, and no measure of hearing or behavior. Test this lead on continuous recordings from additional encounters with known tag response and an independent receiving channel or source location.
