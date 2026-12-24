# Same-clan openings from other areas beat local other-clan samples on 53 of 59 dates

T-680 · [#680](https://github.com/DenisSergeevitch/whales2human/pull/680) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan b85a439](https://github.com/weals-theater/whales2human/commit/b85a439f1bfe2264f4132cb1a52b706060c3fe30) · [Replay](../../experiments/README.md#opening-shapes-across-areas-and-clans) · [Independent code](../../experiments/crossclan_check.py)

**The catalogue comparison passed.** On 53 of 59 dates a library
from the same clan elsewhere predicted opening shapes better than
local records of other clans. The average advantage was **1.074
bits per call**. The clan label may itself derive from repertoire.
This test asks how well that archival classification travels.
An independent biological test remains open.

## What the labels let us predict

Use [Hersh et al. and the Pacific teams, S02 v2](../../SOURCES.md#s02-pacific-codas).
Condition on a known catalogue clan, area and year for a coda with
at least five marks. Before using its spacing, predict the pattern
of lengthening and shortening over its first four intervals. For
each successive ratio, code below .90, .90 to 1.10 inclusive or
above 1.10. The three decisions yield 27 shapes. Type, duration
and final count are absent from the predictor.
[#659](https://github.com/DenisSergeevitch/whales2human/pull/659)
compared timing **within** type and count and found that a shared
pattern beat keeping labels across areas. Our target includes the
mixture of types. These results can coexist.
[#623](https://github.com/DenisSergeevitch/whales2human/pull/623)
tested a single gap.

Exclude 36 invalid dates among 24,237 rows, then 682 missing labels
and 7,326 short or incomplete prefixes. Check unique date, grpvar
and coda_number. Dropping 119 calls in ten cells with under 20
calls left 64 area × clan × year cells (16,074 calls). Of these,
28 lacked earlier local other-clan donors, 12 lacked earlier
same-clan donors elsewhere and four lacked both. The 20 eligible
target cells covered seven clans, five areas and ten years.

For each target cell take strictly earlier years. The two primary
donor pools are disjoint. A third pools all qualifying earlier
history. For each draw sample without replacement the same number
from each pool, the smaller primary size capped at 200. Sizes ranged
from 39 to 200. Add half a count per shape, take negative log2
probability of the observed shape and average loss over 200 draws.
Then average calls within date and dates equally. A target date can
later be used as history. A given forecast never uses donors from
its own year.

## Where each library won

| Target sample | Dates | Same clan elsewhere | Other clans locally | Pooled |
| --- | ---: | ---: | ---: | ---: |
| All 7,347 calls | 59 | 4.462 | 5.536 | 5.015 |
| Exclude 11 GAL target cells, 4,801 calls | 16 | 4.074 | 5.612 | 4.725 |
| CHL_N | 7 | 4.109 | 6.051 | 4.782 |
| ECU | 5 | 4.035 | 5.802 | 5.005 |
| GAL | 43 | 4.606 | 5.507 | 5.123 |
| MID | 1 | 4.271 | 4.626 | 4.101 |
| TON | 3 | 3.992 | 4.598 | 4.335 |

The planned exclusion retains earlier GAL donors. All 16 remaining
dates favored clan over area. Clan beat pooling on 49 of 59 dates
and 14 of 16 after exclusion. The single MID date favored pooling.
The large CHL_N REG cell contributes 3,852 calls. Equal date weighting
limits its influence, and the other four areas also favor clan over
place on average. The script prints each cell and date.

| Rival minus clan in bits | Gain | 95% date interval | Omit each date |
| --- | ---: | --- | --- |
| Place | 1.074 | .824 to 1.350 | .998 to 1.120 |
| Pooled | .553 | .372 to .727 | .530 to .593 |
| Place outside GAL | 1.538 | .987 to 2.230 | 1.275 to 1.623 |
| Pooled outside GAL | .651 | .378 to .940 | .569 to .706 |

All reported intervals use 10,000 paired resamples of target dates
conditional on libraries. Repeated animals, shared donors, common
years and survey protocols may make them too narrow. The required
gain against place was .02 bits. On 1989-04-20, however, local donors
beat clan 4.846 to 6.466 bits. On CSV line 14433 local loss was
2.044 against 7.423 for clan, while on line 19165 clan won .526
to 7.877. The header counts as line one.

## How much does the label itself matter?

Five area-years allowed exchanging whole target clan labels, covering
14 cells, 40 dates and 6,407 calls. Each assigned label selected its
frozen pair of donor distributions. The actual gain was 1.252 bits
against **.918 even after shuffling**. In 999 permutations, 18 gave
at least the observed gain (add-one tail .019). The shuffled advantage
shows why attributing the entire contrast to matching clans would be
mistaken. Labels and histories may be nonexchangeable.

A separate source recount verified all 22,041 sampled loss values.
After scoring we also checked Monte Carlo error. Enumerating all
3,456 permutations of the sampled libraries gave 74 at least as
favorable (.0214). Integrating over all donor subsets using the
hypergeometric count for each shape gave gains of 1.076 bits overall
and 1.527 outside GAL, with 64/3,456 permutations at least as favorable
(.0185). These are arithmetic checks on the same data. The original
decision rule and sampled results stand.

The observed gain could reflect how calls were used to assign clans
or shared annotation conventions. We cannot identify individual
callers, echoes or listeners here. A decisive next test would assign
clan on separate recordings before sampling new encounters at several
sites, mask target repertoires and preserve both local and cross-area
reference sets. No hearing, response or meaning is inferred.


## Follow-up: categorical form profiles (2026-12-23)

In [#1933](https://github.com/DenisSergeevitch/whales2human/pull/1933), @SeiOkami with OpenAI Codex compared held-out-date `coda_type` profiles from the same clan in other areas with profiles from other clans in the target area. This is exploratory reuse of S02 v2, not independent data. The [frozen plan](../../experiments/form-profile-area-vs-clan-plan.md) and [replay](../../experiments/form_profile_transfer.py) use 76 eligible target dates across nine areas (76 target area × clan cells; 22,793 retained 3–10-click rows; 100 supplied types). Target-date log loss favored the same-clan, cross-area pool by **1.378 nats per coda** (95% date-bootstrap interval 1.196–1.567); it won on 72/76 dates. Omitting any one date leaves a gain of 1.346–1.398. The type labels `#N/A` are excluded, as are rows outside the supplied 3–10-click type scope. No 3–10-click row had a missing type; 600 such calls had `#N/A` clan labels and were excluded.

The first attempted run mistakenly included unclassified `#N/A` labels and is invalid: 23,393 rows, 90 dates / 12 areas, and a gain of 1.058 (95% interval 0.833–1.283). A second run excluded those labels but used date-sorted donors contrary to the frozen input-row order; it is also invalid (gain 1.377881, interval 1.195828–1.566969). Both are retained only as invalid provenance. After the order correction, an independent implementation matched the final count, estimate, interval, omission range and date win counts. This supports a clan-associated catalogue profile over local geography in these records. It does not show biological clan membership, transmission, hearing, or meaning: catalogue labels and form typing may be dependent, and the source offers no independent caller assignment.
