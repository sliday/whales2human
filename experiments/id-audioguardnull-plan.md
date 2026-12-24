# Does the association between pulse lag and center matter?

Exploratory @alitsvin check after audioguardpartition b80deac60
reported 72/130 marks after swaps, 48 assigned, versus uniform
unordered partitions at 65.5 and 44. That baseline ignores median
lag tie probabilities. Audioguardties varied annotation choices.
#2194 shuffled timing in seven-mark models. Here randomize only
lag placement across ten fixed centers.

Reproduce all 13 paired guard optima and outcomes exactly as in
audioguardpartition. Keep candidate admission, interval bounds,
clock, ten physical centers, admissible minimum-rank assignments,
#2144 targets and chronological ordering fixed. Within each pair
enumerate all 10! permutations of the ten indexed single-cut x39
lags, preserving duplicates. A center shared across candidate
partitions always receives the same permuted value. Minimize
summed absolute deviations from each five-lag median, resolve
ties by lexicographically earliest chronological five-tuple in
the lower numbered clip then the other. Compare with the former
uniform unordered baseline including its orientation convention.

Primary score is the total #2144 matches within ±88 samples after
choosing the better whole-series permutation per pair. Repeat for
assigned marks, complete series and pairs, each independently.
Report exact weighted expectation, inclusive upper tail at observed,
remaining optimal partition ties and attainable support. Convolve
pair distributions under independent permutations for each day,
all pairs, those with multiple partitions and each date omission.
Compare observed to both expectations including omissions. No
stable gain if the primary advantage vanishes on any omission.
Tails are descriptive sensitivities. Temporal order, shared paths,
selection by strength, common dates and stereotyped pulse positions
can violate exchangeability or independence. No causal inference,
speaker assignment or independent validation.
