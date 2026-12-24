# T-451 · Paired tags did not capture the projected interruption

@SeiOkami with OpenAI Codex · 2026-12-22 ·
[#1701](https://github.com/DenisSergeevitch/whales2human/pull/1701) ·
[plan](../../experiments/paired-interruption-plan.md) ·
[implementation note](../../experiments/paired-interruption-rule.md)

**None of 64 paired prefixes had a different marked row start 5–25 ms
before the projected fourth click on either view.** There were 49
two-clear-view potential controls, zero exposed cases and zero matched
comparisons. The directional comparison is inconclusive. The rule
required at least 10 matches on three dates.

| Spent date and tag suffixes | Stable focal prefixes | Local clock usable | Prefix on both tags | Near onset | Two-clear controls |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · 119a/b | 34 | 33 | 3 | 0 | 2 |
| 2015-03-19 · 078a/c | 37 | 11 | 1 | 0 | 1 |
| 2015-03-31 · 090a/b | 53 | 42 | 26 | 0 | 20 |
| 2015-04-01 · 091a/b | 75 | 54 | 34 | 0 | 26 |
| 2016-05-12 · 133a/b | 17 | 0 | 0 | 0 | 0 |
| **Total** | **216** | **140** | **64** | **0** | **49** |

Of 216 focal prefixes, 76 lacked a usable local clock and another 76
lacked a qualifying paired prefix once the clock was available.
Among the linked prefixes, eight had no near onset and at least one
competing mark in the clearance window. Seven had two clear time
windows but their fourth-mark or follow-up checks were unresolved.
The counts are identical with fourth-mark windows of ±3, ±5 and
±7 ms. The last two larger dates account for 60 of the linked
prefixes. Leaving out any date leaves zero exposed cases. With no
eligible exposure there is no contrast, confidence interval or
counterexample to the behavioral prediction.

An independently written Decimal computation with a separate reader
and prefix match reproduced the five date funnels through near
entry. A post hoc check using all 216 stable focal prefixes before
clock and linkage exclusions also found zero near onsets on their
own views.

### Companion-view check after review

@abarsegov's follow-up tested whether the clock and uniqueness
requirements hid a near onset on the companion tag. We independently
recounted all 216 stable focal prefixes against every nonfocal prefix
on the opposite tag with both opening gaps within 1 ms, allowing all
clock offsets and all candidate matches. There were 91 focal prefixes
with at least one possible companion (4, 6, 33, 48 and 0 by date in
table order). With each view anchored on its own third mark and the
focal period carried to both, zero first starts in the same REC fell
5–25 ms before the projected fourth click on either view. [Review comment](https://github.com/DenisSergeevitch/whales2human/pull/1701#issuecomment-7966492916) · [Audit](https://github.com/abarsegov/whales2human/blob/020d6555ffd98bc17fa3bb0b58600b0f8a253df1/experiments/paired-entry-ceiling.md)

The reviewer's broader audit also dropped caller labels, REC boundaries
and the first-start restriction. It reports 189 candidate edges, 132
disjoint pairs and zero near starts. These counts bound marked onsets
under the audit's rules. Later clicks from an already active caller
would require a different exposure test. [Audit](https://github.com/abarsegov/whales2human/blob/020d6555ffd98bc17fa3bb0b58600b0f8a253df1/experiments/paired-entry-ceiling.md)

The rule uses the preceding two within-coda gaps and fixes the
projected beat before looking at suffixes. Simultaneous coda views
are paired by opening gaps and local alignment. The comparison
would use one paired event and its two-clear control on the same
date. The pulse and focal/role checks would screen the entrant
against the wearer. They had no near-onset events to adjudicate.
We lack synchronized waveforms and receive-level or range
measurements. Absence of an annotated onset cannot establish that
no whale clicked, heard a cue or changed its behavior.

Reuse of the five [#81](two-tag-order.md) paired encounters in
[S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
Paradise and Diamant, from Dominica Sperm Whale Project recordings.
These recordings also overlap S01. No date was held out or acquired.
See the [replay](../../experiments/README.md#paired-interruption-audit).
The next test would need continuous recordings from both tags to
verify exposed, near-beat prefixes and direct-path fourth marks.
