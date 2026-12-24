# Which replacement peaks overlap other annotated windows?

Exploratory @alitsvin check after audioblindpulse 55cb16dfe found
24 of 130 extra query picks near another original mark. Markcompetition
examined Remote and S04, sharedmarks used original windows, and
markambiguity varied tied sets without these blind selections.
Here link each extra pick to the full shared recording clock and
test its contribution to the frozen lag and cosine decisions.

Use the 81 blind clips and all original trials, screened and unmixed.
Reproduce the 88-sample inclusive recovery against #2144. For each
unmatched pick inspect exact center, ≤88 distance and any shared
sample of [-88,353) cuts separately. Project all 362 clips through
pcmshort 99ebd0950 exact variable PCM links ≥64 samples. Verify
offset consistency and overlapping samples. Other aligned clips
outside the 231 labelled bank and both disputed 2 ms endpoints
171 and 190 count as uncertain labels. Include them as ambiguity
checks. For each relevant clip use all tied optimal mark sets of
markambiguity 4db5d7aeb (nearest detections within 2 ms, scales
.99,1,1.01, centers .495–.505 by .00025 seconds). Reproduce the
231-bank sets. Missing or invalid other alignments remain uncertain.

For each definition call a link robust only when one other clip
of a different label always matches across its tied sets, with
no possible own, same-label, second-label or uncertain-label match.
Report ambiguous and unlinked picks, distinct windows and dates.
No detection or catalogue label identifies the physical emitter.

Group frozen jitter-to-blind losses and gains by presence of robust,
ambiguous or no alternative link among perturbed clips. Primary
definition is ≤88. Include exact and window overlap sensitivity.
Compare query-only, reference-only and all roles on the same trials,
raw credits and original equal-date weighting. Separately for query
search remove exactly one extra pick and restore each missing
original in turn with equal weight. Recompute native x39 and x9–38
cosine as in audioblindpulse, preserving all other blind picks.
Average repairs equally per pick then by original trial weights.
Tabulate net credit and gross recovery and harm. These diagnostic
swaps do not assign an extra to a unique missing click. No new
thresholds or independent recording claim. No raw marks exported.
