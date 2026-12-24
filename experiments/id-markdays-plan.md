# Does a second high daily score survive a full component refit?

Markcoverage found 27 natural hits and one error by requiring
#2145 daily confirmation after #2221 agreement. #2336 markvote
required agreement after historical component refits but did not
require daily confirmation. #2320 kept training fixed when changing
gallery days. Mark161 already exposed a sharp Feb 18 threshold loss.
Here audit both checks together with no tuning.

1. Reconstruct #2221 base (.80) and gate (.80 plus direct agreement),
   primary gate, on the 144 natural and 305 masked trials. For both
   require at least two prior label-day scores ≥.80 for the original
   winner. Match original daily support and markvote refit counts.
2. Remove each historical PCM component after masking, recompute
   verifier fit, scaling, reference scores and all-prior pair choice.
   Retain a daily issue only when every deletion reproduces the same
   daily-confirmed label. Apply markvote's unsupported rules.
3. For each original daily issue and removal count overlapping causes
   and mutually exclusive first failures in order of fewer than two
   reference dates for the original winner, fewer than two original
   confirming dates surviving, support or ranking failure, fewer
   than two updated confirmations for that winner, mean threshold,
   then direct disagreement. A remaining date with fewer clips is
   still available. Count loss and replacement of confirming dates,
   including lost daily scores with original dates intact.
4. Report dates, masked status, hits and errors, drops of Feb 18
   and a diagnostic ignoring the 161 deletion only. Show score
   and gap at the same retained budget among original daily issues
   within each date and mask, using smaller clip number for ties.
   Track unsupported cases, cold starts and common recordings.
   These are retrospective tests of reused catalogue decisions.
