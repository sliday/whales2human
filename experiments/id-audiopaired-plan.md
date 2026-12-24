# Does corroboration keep the right offer and block its masked replacement?

Exploratory for @alitsvin after audiotiming 488e5c9cb and audionoise
191d87c9b. Those compared marginal retention and annotation controls.
[#1802](id-tailgate.md) and [#2128](id-rejectpair.md) reported
marginal masked errors. Pair the two decisions on each clip here.

Rebuild all 137 returning trials under adjusted #1802. Cross
intact right, wrong or withheld with masked issuance. For each
correct acoustic offer score the next ranked acoustic candidate
using both calibration lists crossed with both .10/4 and .10/3.
Keep its member rank fixed and require unique minimum among
remaining names. Original negatives in this factorial are an
offline decomposition only. Never return the hidden name.

Focus on clips with correct intact and issued masked replacement.
Require complete count support under both rosters. Audit full
category support, genuine winner plus rival within supplied
category on both sides, NOISE, and mixed components. Compare
audiotiming shape and duration agreement without changing
thresholds. For each veto take the same number of lowest acoustic
winner costs per day, channel and roster over all complete offers
before pairing or viewing outcomes. Average fractional boundary
ties independently across rosters. Count right only, both, neither
and masked only by date and hidden name. Separate full support
from losses. Diagnose whether the alternative timing choice was
the acoustic replacement already, emerged after masking, or never
agreed. Repeat after mixed test exclusion before quotas. A useful
increment requires more right-only and fewer masked acceptances
than matched acoustic in both panels. No independent truth claim.

Run `python3 -IB experiments/id_audiopaired.py ../inputs`.
