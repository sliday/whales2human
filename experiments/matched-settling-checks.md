# Additional diagnostics before matching

The original two #1112 scripts were rerun, reproducing their published
counts. No new scores or matches viewed. Add one earlier control from
[-10,-8) to [-6,-4) so neither block is included in the matching features.
Report continuous median pitch variation normalized to [-2,0) per device,
with day weighting for the mean of daily medians. To show how rapidly a
decline develops, include [0,1), [1,2), [2,3) and [3,4) as descriptive
9-increment windows compared with [-2,0). A one-second block has a different
sampling variance. No timing inference. To measure overlap across cases,
count control pairs sharing any of the [-4,4) blocks on either device and
thin chronologically within each day, taking the first event and dropping
later events with overlapping control windows relative to retained sets.
Do not use these results to change the decision.
