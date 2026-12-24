# Does a distinct longer-lag peak warn against a recording link?

Exploratory diagnostic owned by @alitsvin on the same ADEON days
as [#2227](https://github.com/DenisSergeevitch/whales2human/pull/2227).
Earlier linkage outcomes and support counts are known. No independent
replication or animal, listener or behavioral inference. The question
is whether the later recording alone signals a potentially unreliable
IPI before accepting its nearest earlier file. The target is its
designated companion file. Missing means that file did not qualify.

[#2222](https://github.com/DenisSergeevitch/whales2human/pull/2222)
counted high longer-lag peaks in small-IPI groups.
[#2237](https://github.com/DenisSergeevitch/whales2human/pull/2237)
compared joint and cepstral nominations. Here the rival comes from
the same joint curve as the winner. The
[extractor](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon_wideband_ipi_extract.py#L381-L404)
selects the highest peak from 4.2 to 8.2 ms inclusive more than 0.30 ms
from twice the winning lag. It can select the winner itself. Exclude
missing or identical lag from ranking and report that loss separately.

## Frozen comparison

Replay #2227 on its published scalar inputs. Drop DEV on both sides.
At the end of each later excerpt with joint height >=4.5, search all
before files independently meeting that cutoff with earlier UTC filename
timestamps at the same site, AMAR and season. Issue the unique closest
joint IPI within 0.25 ms inclusive (absolute difference in 0.0001 ms
units). No ties, timestamps in scores or use of the designated partner's
measurements to prioritize a query. Keep every failure visible.

Rank issued links with distinct query rivals by **smaller aft_lg_nonharm_z**
first, against smaller selected IPI distance, higher query joint height
and uniform retention. The rivals may simply reflect overall signal
strength or lag range. Compare the same links without changing nomination.
Retain exactly half by weight within each site, AMAR and season, splitting
boundary ties proportionally, uniform weight 1/2 for random retention.
This is batch evaluation, with no learned parameters or online threshold.

Primary test on the last season 2019–2020 only. Earlier 2017–2018 and
2018–2019 seasons are descriptive. All pools restart each season. Support
inspection found 35 self-peaks among 107 queries. Only 21 issued distinct
cases in the last season include six with missing companions. Repeat
excluding BLIND_PEEKED on both sides and rebuilding pools (13 and two).
Show all queries, nomination losses, self-peaks, hits, wrong with partner,
issued missing and holds. Show each site and leave each out. Favor the
rival if it keeps fewer missing links than all controls with at least
as many hits and no more present errors. Require the direction against
distance to survive each informative site omission. Otherwise report
failure or insufficient variation. Dependent pools and few deployments
preclude confirmation. Verify input digests, replay #2227 nominations
and independently check retention weights and totals.
