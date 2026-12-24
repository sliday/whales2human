# Does removing unit information help detect missing template names?

Local exploratory reuse for @alitsvin. Offerglobal tested threshold
and stable assignments with global S01 templates. Newcaller (7e3fa5001)
tested continuous missing-name AUC within unit. Here change the
gallery and then the test support separately. No threshold tuning.

Use newcaller S01 calls, positive four-digit labels, supplied
alphabetic single unit for screening only, nonempty uppercase
non-NOISE type, 3–10 clicks, positive duration and gaps at four
decimals. Remove all day/gap copies before selecting labels. Compare
strictly previous daily mean share and duration templates per ID
within type/count across units versus the same within unit. Require
two or more names. Verify unambiguous membership and unchanged
missing status. Record nearest candidate's unit from previous days
after scoring. Use raw nearest distances and divide by half nearest
rival separation. Average ratios over tied nearest names within
1e-12, exclude zero denominator cells from joint comparison.

Compute missing vs enrolled AUC within day/type/count, larger
score predicts missing, ties within 1e-12 get half. Average calls
within ordered ID pair in a cell, pairs equally in cell, cells
equally on date and dates equally. Also balance cells per date
within ID pair, dates within pair then pairs equally. Separate
first raw S01 dates vs prior names missing this type, before 2011
vs 2014–16, and same-unit versus cross-unit query pairs while
retaining global templates. Compare local and global on identical
pairs with original local weights. On these pairs first keep local
nearest but allow global rivals to change its radius, then switch
to global nearest. Report nearest crossing rates. Separate new
dates from new comparisons on old dates. Omit each test date
without refitting. Lack of mixed first-day support prevents claims
about truly unseen names. No independent identity claim.

Run `python3 -IB experiments/id_newglobal.py ../inputs`.
