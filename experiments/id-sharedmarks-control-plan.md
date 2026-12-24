# Does dropping as many clips from the same cells also raise errors?

After observing the one-name refit increase weighted false issues
from 9.72% to 15.97% and the 5560+5561 fit from 40.48% to 59.64%,
compare removal with 199 matched draws. In each draw use NumPy
default_rng(2144) in sequence to assign 231 uniform keys in #1754
CSV order. Retain the smallest keys per date and label up to the
same surviving count as after collision removal. Break ties in file
order. Keep this choice across all folds and both masking designs.
Use #2141 weighted fits on the same components. Keep all test clips
then restrict scores to the fixed unflagged queries as before.
Compare false rate, correct coverage and precision. Describe an
unusually high false rate only if fewer than 5% of draws tie or
exceed it on both query sets for that mask design. This diagnostic
uses known annotations and cannot identify the cause of the shift.
