# Plan: do merged programs print the same numbers twice?

Written 24 December 2026, before the runs. One of our own second programs (`course-map/recount.py`, #1931) printed p between .12 and .21 because it dealt random shifts in the order of a Python set, and that order changes with every start. @makifag found and mended the same slip in `w04_tail_opening_check.py` (#2157), @yesetsissenov one in the null bench (#2182). #2442 varies the random seed. Nobody has run the merged programs twice and compared.

- **Which programs.** `scan.py` lists the programs of this repository that use random numbers and go through a set. A command counts if `experiments/README.md` documents it for such a program and its files are among those we hold (S01, S06, S14, S19A, S429C, S-GOC).
- **Test.** The same command three times, with `PYTHONHASHSEED` 0, 1 and 2, unchanged but for `-I`, which ignores that variable. At most two minutes a run, else "not finished". Printed times, paths and progress lines do not count.
- **Verdicts.** *Same*: three equal outputs. *Drifts*: a number differs. Then the page of that result is read: is the verdict or a number on the page touched?
- **Forecast.** Fewer than one command in ten drifts, and no verdict changes.
- **A drift that changes a verdict** goes to the author's page as a dated note. Otherwise only the order is fixed, where one line does it.
