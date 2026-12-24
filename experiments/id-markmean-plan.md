# Average over distinct alignment sets before learning and matching

Follow-up to #2221 and markambiguity. Markfit removed 64 of 231 clips and markhybrid traced losses to the direct classifier. Markstress varied test-side windows. Here retain every clip, give each distinct maximum-hit detection list equal weight, and average all 40 per-set features prior to fitting both stages, building the gallery and scoring queries. The last coordinate is an expected lag and need not be a physical peak. No weighting by number of grid matches.

Preserve original chronological schedule, PCM purges, .80 threshold and agreement rule. Match the baseline to all 449 recorded decisions. Primary contrast is unrestricted natural reranked hits, with gate errors as guardrail. Report gains/losses and refusals by date, true label, masked label, deletion of each evaluation date and ID, and separate naturally absent and hidden errors. Do not count as robust if a gain disappears on deletion or gate errors rise.

For each ambiguous query remove each admissible set in turn and average the others, without changing mean training, model or historical gallery. Count query decisions changed by any deletion and loss or gain of hits, by schedule, separately for 2 and 3 sets. A repeated mask or deletion gives no new independent query. No optimization over labels or thresholds.
