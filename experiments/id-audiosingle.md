# A single mixed reference accounts for ten retained hits

On the original four-name [#1802](id-tailgate.md) offers the
only five-click example of 5703 corroborates **10 of 18 shape
hits**, one on January 26 and nine on February 18. It also rejects eight wrong intact
5703 suggestions and all nine masked suggestions of 5703.
Removing that reference makes every originally issued intact and
masked roster incomplete. Thus requiring complete support after
mixed training exclusion withholds **all 83 intact offers and 66
masked errors**, losing 72 hits before a timing decision.

## Hold the acoustic offers fixed

The five-click subset includes 49 correct and ten wrong offers,
plus 59 errors with the true name masked. Remaining retained counts
follow. Balanced rows are exact expectations. Reduced timing pools
are diagnostic only. They always withhold a 5703 suggestion and
have only two timing candidates on masked trials.

| Timing references | Hits | Wrong intact | Wrong masked |
|---|---:|---:|---:|
| Full shape |18|1|17|
| One each, shape |22.83|0.51|21.97|
| Full duration |18|1|10|
| One each, duration |22.63|0.66|14.55|
| Remove 5703 from shape |8|2|18|
| Also exclude mixed training components |14|2|35|

Among the 41 intact and 50 masked offers for other names,
removing 5703 as a timing rival adds one wrong intact and one
wrong masked acceptance and zero hits. The ten lost hits all come
from withholding 5703 itself. Equalizing sample sizes by drawing
one example per name retains more hits and more masked errors.
The single 5703 example stays fixed in every draw. There is no
way here to estimate how it would behave on another exemplar.
After removing mixed test components the original shape counts
are 15/1/11 and the reduced unmixed training counts are 6/1/18.

## Separate acoustic roster without 5703

Use the identical adjusted rule with 5560, 5561 and 5727 available
from the outset. It offers 50 correct and two wrong on 109 known
queries. Five-click support retains 45 correct and both errors.
Requiring matching type as well would leave 38 offers. The
five-click timing pool sizes fall from 16/19/16 to 7/7/12 after
mixed training exclusion. All 47 offers remain comparable.

| Shape reference selection | Full pool hits / errors | Unmixed training hits / errors |
|---|---:|---:|
| All available |10 / 2|15 / 2|
| One each |14.76 / 0.87|13.68 / 1.08|
| Seven each |12.55 / 1.02|14.11 / 2|

Duration retains 15/2 with all references and 5/2 with unmixed
training. Excluding mixed test components too leaves 25 supported
offers with 24 correct. Shape retains 5/1 with all training and
6/1 with unmixed training. Thus the five-hit difference shrinks
to one on this subset.

There are **zero acoustic offers on 109 masked trials** in this
roster and zero on the 28 queries from removed 5703. Timing has
no opportunity to improve either result. Both rosters withhold
on all 16 queries from 5130. Three 2007 errors per channel under
the three-name roster fail the full median timing rules. The two
channels share clips. The strict same-type four-name test has
zero support. No independent attribution follows.

## Replay

[Plan 703c7f52b](id-audiosingle-plan.md) · [Code](id_audiosingle.py)
· [Acoustic and timing support](id-audiosingle-audit.csv)
· [Votes](id-audiosingle-votes.csv) · [Results by day, label and winner](id-audiosingle-summary.csv)

Run `python3 -IB experiments/id_audiosingle.py ../inputs`
with S01 and local #2141 id-pcmfolds-edges.csv. Reuse audiotiming
488e5c9cb's [costs and ranks](id-sequence.csv), [links](s07-join-audit/clip-rows.csv)
and original mixed-component flags derived from the overlap graph.
S01/S07 recordings and catalogue labels from Sharma et al.,
Paradise et al. and DSWP (CC BY 4.0). Exclusion affects timing
references only. Acoustic scores remain exposed to mixed audio.
For a draw of seven, a sorted distance at zero-based index i
in a pool of n is the median in C(i,3) × C(n−1−i,3) subsets.
Integrate its probability against the independent chance that
every rival median exceeds it by more than 1e−12. No selected
draw or threshold. In the tables k=0 means all available and
drop=1 removes 5703 only from timing. Unsupported draws abstain
and have blank votes. Expected counts do not imply independent
trials.
