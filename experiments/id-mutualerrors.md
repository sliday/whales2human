# A masked error and an outsider call point exactly back to one another

[Plan d0179a945](id-mutualerrors-plan.md) · [Event pairs](id-mutualerrors-pairs.csv) · [Mask scenarios](id-mutualerrors-scenarios.csv) · [All calls](id-mutualerrors-calls.csv) · [Counts by date](id-mutualerrors-results.txt)

**Strict reciprocity cannot guarantee correct track assignment.**
In the Nov 1 interior recordings AMAR384.20191101T210618Z.flac
and AMAR705.20191101T205956Z.flac, two different reciprocal pairs
pass both frozen waveform reviews.

- In natural review, sample **544525** on 384 selects **5839773**
  on 705 and the reverse selection returns to 544525. The first
  track call agrees with its automatic label. The reverse query's
  track is absent from its early links.
- In the published single-link stress test with the correct forward seed hidden, **552032** selects
  **5847435**, whose natural reverse outsider call selects 552032.
  Both decisions are wrong by construction or by absence. This
  candidate was noticed before the audit. The original unmasked
  forward query abstains. No pair with two natural errors survives
  both waveform gates.

## How much remains?

| Panel and review | Exact natural pairs | Both correct | One error | Both wrong |
|---|---:|---:|---:|---:|
| Transfer timing | 128 | 116 | 5 | 7 |
| Transfer waveform | 75 | 75 | 0 | 0 |
| Interior timing | 40 | 37 | 2 | 1 |
| Interior waveform | 20 | 19 | 1 | 0 |

On transfer, 75 of 120 forward hits and 75 of 150 reverse hits
survive both waveform reviews. Of the 45 lost forward hits, 28
lack support, 13 receive no return call, three return to a different
event and one fails the return waveform gate. Of 75 lost reverse
hits the corresponding counts are 49, 16, three and seven. The
75 survivors split 8, 24 and 43 across Oct 30, Oct 31 and Nov 5.
Neither reverse masked waveform error has a supported forward query.

On interior, only Nov 1 has reverse calls. Reciprocity retains 20 of
38 correct forward calls and 19 of 55 correct reverse calls, plus
one of four reverse outsiders. Of the other three outsiders, two
lack reverse support and one receives no timing return. The only
forward masked waveform error passes its natural reverse review.
The only reverse masked waveform error lacks support. Both-masked
timing tests have three exact pairs on transfer and none on interior.
None pass waveform review in both directions. Mask availability
depends on true membership and cannot act as an operational filter.

## Scope and replay

Rebuild every timing gate in integer samples. Take the nearest pooled
event to each issued prediction without consulting receiving track
labels. Require a unique exact reverse query and return to the same
file and sample. Keep the existing waveform review sets without
refilling. Missing support in the natural return checks comes from
no competing window or falling outside the query interval. No
nearest-event or query ties arise. The timing event can differ
from the correlation maximum. The two orientations reuse both
signals. None of these tests establish physical source identity.

The ledger counts 191 distinct pairs across 194 exact scenarios.
Three recur under two mask settings. Each nonempty ledger cell gives
forward and reverse categories then waveform retention bits. In
the summary F starts on 384, R on 705. Backmask 0 always checks
the natural opposite query. Filter 1 requires waveform acceptance
on both sides. A return refusal is separate from unavailable support.

Use Python 3.11 standard library with the [#1631 windows](id-lagtag-windows.jsonl),
[weakangle](https://github.com/alitsvin/whales2human/tree/90d937f5c0cad61b739bbf8301a2ec6cb6f1144c/experiments) decisions and [weakreverse](id-weakreverse.md)
windows and decisions. All input hashes are checked. Credit UNH
and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
Place the linked forward tree at ../review2327 and run from this project root.

```bash
set -eo pipefail
python3 -IB experiments/id_mutualerrors.py ../review2327/experiments experiments | cmp - experiments/id-mutualerrors-results.txt
git diff --exit-code -- experiments/id-mutualerrors-*.csv
```

The [two-link prototype](id-maskpolicy.md) refuses the masked example
because only one link survives. The natural example does not rely
on masking and survives the additional [inverse test](id-linkcycle.md).
