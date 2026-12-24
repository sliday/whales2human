# Are two names using exactly the same click feature window?

Exploratory audit after [#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141)
found mixed labels on 61 of 69 shared-audio links. [#1511](id-coincident.md)
deleted close anchors for selected same-type pairs and [#1519](id-joint.md)
excluded nearby marks from a grouping test. Here check every matched
mark and every actual feature window in the 231 labelled S01/S07 clips
used by [#1399](id-pulse.md). No requirement on coda type, positive span
overlap, training support or whether every annotated click matched.
Shared audio or a partially overlapping window is no evidence by itself
that a name is erroneous. No new caller or behavior labels are inferred.

Use [#1519](id_joint.py) exact shifts on all 362 crops. Seek a
nonconstant exact 1102-sample block aligned in either crop, require
a unique offset and exact equality across the full intersection
of at least 2205 samples at 44100 Hz. Require consistent shifts on
all paths. Map #1399 integer anchors onto connected clocks. Compare
all labelled crop pairs per component. Count exact timestamp ties,
partial feature intersections (absolute anchor difference 1 to 440
samples), and opposite anchors contained in the other window
[anchor−88, anchor+353). Count same and different labels separately.
Audit also all pairwise exact nonconstant 441-sample window identities
by PCM bytes even outside this alignment graph, and verify that
coincident clocks imply equal windows. Report pairs, unique affected
anchor occurrences and clips by day and name including 5130, and
whether windows repeat over held-date boundaries.

Define a collision as a nonconstant identical full window used by
different names. If present, flag both entire clips. Repeat the
[#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141)
one-name and 5560+5561 comparisons using its frozen folds and fixed
reference threshold .80. Run original and component-weighted fits
both before and after removing flagged training clips, preserving
its component IDs. Hold all test dates out intact, then separately
report rates among unflagged queries. If any candidate disappears,
report lost support and stop that comparison. Report the false,
coverage and precision screens (<=10%, >=25%, >=90%) and direction
of weighted versus original false rate overall and after each held
date deletion. Keep missing and known denominators separate and
average trials within component then equally across components.
The flag uses hidden annotations diagnostically. Even an exact
collision cannot by itself determine which animal produced a sound.
