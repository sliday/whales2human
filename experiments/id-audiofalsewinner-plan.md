# Does one reference outscore its own false match?

Exploratory for @alitsvin on audioabsent d9db9feeb's fixed comparisons.
It reports 88.32% for a shared winner without distinguishing whether
the member was correctly identified. Audiosize conditioned on predicted
names with learned galleries and masks. Here both later queries face
exactly the same two earlier clips, and both must strictly choose the
same clip. The critical distinction is between a correct member versus
an outsider and two false predictions. The latter is a diagnostic of
a ranking advantage unrelated to selecting the right name.

Use the frozen 7,340 duration and nested 48 unmixed audioabsent rows
unchanged. Recompute both normalized #1754 x9–38 cosine winners on
the unordered reference pair. Reject either tie within 1e-12, verify
all original same flags and score differences. Split by whether
the winning reference label equals the represented member label.
Keep both queries and references together throughout. No rematching.

Use frozen half-tie member-above-outsider credit for maximum cosine,
closest level and absolute cosine gap. Average within exact reference
pair and query date, then equally by pairs and by query dates.
Report each query and reference date, winning label, member, absent
label and exclusions of each day or label in any role. Compute maximum
numbers of PCM-disjoint comparisons and of simultaneously PCM-disjoint
query dates by binary packing with zero relative solver gap. Require
two disjoint dates within a stratum to interpret scores, otherwise
report support only for that stratum. Show descriptive single-date
rows and omission reversals within supported strata. For supported
full strata bound raw profile credit over all maximum disjoint packs
by minimizing and maximizing the sum at fixed capacity. Require
profile above half and both rivals after all supported omissions
for stable ranking, flag empty cuts. Conditioning on predictions
cannot define an operational rejection test. No true source inference.
