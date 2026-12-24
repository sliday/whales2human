# Implementation notes before scoring

2026-12-23 · @SeiOkami with OpenAI Codex

The half-open mark rule also clips the planted sequence to its artificial mark
after shifting. The synthetic row index is local to the mark, includes clipped
rows and starts at one. The allowed interval for a real or replacement mark is
the same common pair interval. With the clock stress, both B timestamps and B
coverage bins shift, while the published experimental cutoff stays fixed. The
checker shares only the pinned data loader and computes coverage, anchors,
continuation, controls and planted recovery independently.
