# Does one unstable test pulse flag a bad suggestion?

Exploratory for @alitsvin on audioprior a9edfdd74 (#2534).
Galleryjack removed past days, markmask removed duplicated
windows, markstress varied tied peak sets and markoffset moved
all cuts. Here delete exactly one query contribution at a time
from the autocorrelation mean, never from timing or the fit.

Reconstruct #2144 cuts from S07 and verify 30 profile bins against
all 231 #2130 input rows. Freeze the 2005 chronological training
pools from audioprior, including each omitted label, original or
component-purged history and full or profile-only inputs. Reproduce
all 1,084 baseline predictions. For each query remove each detected
441-sample cut separately before averaging the remaining curves
and taking bin maxima. Leave count, S01 gaps, other peaks, scaling,
model and winner offered unchanged. Never retry a backup.

Primary rule on the 253 common calibration-available slots per arm
keeps a forced offer only if every deletion preserves its unique
winner. Secondary .90 rule starts from original .90 offers and
also requires .90 after each deletion. Repeat on all 271 slots
including warmup. Compare to highest original maximum probability
and top-two probability gap at identical accepted counts per date
and omitted-name roster, fractional boundary ties. Freeze budgets
before scoring. Report retained hits, known errors and hidden
errors, withheld and changed calls. Drop one date and one mask
at a time. Also remove a test label with selections held fixed
(loss of matched volume reported). No superiority claim unless
more hits and fewer hidden errors than both controls across all
arms and date/mask omissions. No independent caller attribution.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiopulse.py ../inputs`
with local audioindependence components and audioprior slots.
