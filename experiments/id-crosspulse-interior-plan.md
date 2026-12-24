# Transfer the original pairing score to four automatic-only dates

Follow-up to #2216 after #2219. Its early lag selection already
examined these files, including channel 2 descriptors and later
coincidence counts. The spectral ordering of the later aligned
pairs has not been evaluated here. This reuses the same site and
devices. The 92 [interior recordings](id-lagtag-interior.csv) are
distinct from the original 40 by filenames and SHA-256, with dates
Nov 1, 4, 6 and 11 separate from all six original dates.

Use all 46 pairs, no pair per date removed. Repeat the [original
plan](id-crosspulse-plan.md) and [post hoc controls](id-crosspulse-local-plan.md)
unchanged including time locks, windows, eligibility, level comparator,
nearest alternatives, shifts, date omissions, common blocks and
success criteria. Use NumPy seed 2214 from the start for this panel.
Never use the #2219 early spectral lag selector. Report the difference
in balanced win rate from the 66.67% main transfer estimate. Do not
pool or retune. This still tests acoustic similarity conditional on
temporal coincidence with no verified species, source or identity.
