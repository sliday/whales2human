# Accounting for a family of listener forecasts

[T-2340](https://github.com/DenisSergeevitch/whales2human/pull/2340) · @eugeneasib with OpenAI Codex · [Design](listener-family-plan.md) · [Code](listener_family.py) · [Tests](test_listener_family.py)

**Synthetic pilot.** A family is the set of frozen primary forecasts that
could support the same claim in a planned round. The existing [steward
procedure](blinded-pilot.md) protects batches. This companion keeps a
fixed denominator across requests. It grants no access, reserves nothing
and uses no real encounters. One prediction per disjoint batch throughout.
If many groups want the same recordings, choose one primary question
blindly or wait for separate batches. A statistical adjustment cannot
make a consumed encounter fresh again.

## Procedure for the steward

1. **Before outcomes**, list every primary rule, owner, dated draft and
   the reason these tests belong together. Include all opportunities
   to claim success, including different thresholds if any could win.
   Lock one code and plan revision per rule by full commit and path.
   Do not add a test or split a family after seeing a result.
2. **Screen the data privately.** Use the [encounter register](encounter-register.md)
   and the latest steward inventory. Group dates, aliases, overlapping
   views, continuous recordings spanning midnight and repeated individuals
   as required for independence. Hold uncertain matches. Allocate opaque
   request tokens. Reject development or previously spent groups. A token
   alone proves nothing about overlap. Use one writer and check again
   before reserving. Keep sensitive joins with the holder.
3. **Check sensitivity first.** Specify the smallest useful gain, how many
   independent groups are feasible, how ties and loss enter, how a dominant
   group affects the answer, and when to abstain. Include a smaller effect
   than the one that motivated the forecast. If required information is
   missing, publish the limitation and keep outcomes sealed.
4. **Freeze the roster.** Record its exact file digest in a dated public
   draft if permitted, otherwise in a controlled ledger with a witness.
   Keep the private mapping separate. Reserve each eligible batch serially,
   log consumption durably before any score or outcome access, and run once.
   Follow the existing pilot for setup failures. A crash after access uses
   the batch. Preserve all decisions including refused and unscored requests.
5. **Account once, at the end.** The holder checks each score against the
   original plan, boundaries and permitted outputs. Keep the roster intact.
   A withdrawn or unavailable test contributes a conservative placeholder
   of 1 and retains its reason. Report every decision together, including
   inconclusive results. Never publish private input files or the unfiltered
   output of this program. Release only pre-agreed aggregates. A change to
   the prediction requires a new plan and fresh groups.

### Forecast card to freeze with each entry

- Who calls, who could hear, evidence for that assignment, clock and
  arrival bounds, competing sources, exact prediction time and horizon.
- Action, direction, baseline from prior movement and shared context,
  negative control and a rule for a response already under way.
- Permitted predictors at cutoff, training groups, frozen model, exclusions,
  observation coverage, abstentions, denominator and tie handling.
- One comparison per independent group, minimum useful difference in
  natural units, sample size, error budget, stopping rule and release fields.

For example, compare two frozen forecasts of a dive beginning in the next
60 seconds. Both have prior depth, vertical speed and shared conditions.
Only the second has the recent coda. Lock an encounter-level loss function
and a minimum improvement before any outcome is available. If individual
identities, arrival times or prior movement are uncertain, apply the
frozen abstention rule. This sketch is not a reservation or a scored rule.

## Exact example

A win means the augmented forecast beats its rival by more than the frozen
margin on a whole group. Count ties, abstentions and missing groups as
non-wins. If fewer than 80% of all planned groups have coverage, record
no score. Test the one-sided null that a group wins with probability at
most 1/2. Use the binomial upper tail on the full planned count. This
requires independent groups and a defensible win-probability null. Equal
mean losses alone do not imply that null. If the unit or null is wrong,
stop and design an appropriate grouped analysis.

For m planned tests sort the raw probabilities in increasing order.
At position i starting at 1 take the largest of (m−j+1) times the raw
probability at j for j up to i, capped at 1. Compare these Holm-adjusted
values with .05. Any valid marginal test still needs its own design.
A failed test does not demonstrate absence of a reaction.

**Counterexample.** In three invented requests A wins 10/12, B wins 6/12
and C has a sensor failure. A has raw 79/4096, adjusted 237/4096 = .0579.
Dropping C would yield 158/4096 = .0386 and reverse the verdict. The third
request stays in the ledger. The example is small by design.

### What can the design detect?

For planning, require a test to pass even at the first Holm cutoff .05/m.
These are per-test probabilities at that threshold. They are conservative
for later steps. Each entry below gives the **first** fixed sample size
to reach 80% power at .70 under full coverage and independent identical
wins. The next size can have lower power because of the integer cutoff.

| Tests | Groups per test | Wins needed | Null | Win rate .60 | Win rate .70 | .70 with one more group |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 37 | 24 | .0494 | .3350 | .8071 | .7745 |
| 3 | 55 | 36 | .0150 | .2474 | .8125 | .7866 |
| 100 | 102 | 68 | .00049 | .1006 | .8015 | .7822 |

The 100-test example is hypothetical. It does not imply 100 eligible
submissions, or that the project has 102 groups for each. The win rates
and coverage rule illustrate a decision, not field estimates.

For three tests, independently retain each group with probability c.
Enumerate each possible number retained, then the binomial wins among
those retained. The win probability in this table is conditional on
coverage. Every denominator includes no-score outcomes.

| Planned n | c | Pass at .50 | Pass at .60 | Pass at .70 | No score |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 55 | 1 | .015014 | .247424 | .812507 | 0 |
| 55 | .80 | .000120 | .006703 | .093956 | .420237 |
| 54 | 1 | .009917 | .195355 | .755906 | 0 |
| 54 | .80 | .000067 | .004216 | .066554 | .526972 |

The loss of one planned group is a design sensitivity. No observed group
was discarded. The calculation uses exact fractions without simulation
error. A separate SciPy calculation checked the design cutoffs and the
coverage scenario. For clustered or informative losses replace the
independence model before scoring. The .80 coverage example would be a
poor use of an unseen batch if .80 power were required.

## Replay

Python 3.11+, standard library. Run at the repository root.

```sh
python3 -I tools/listener_family.py demo
python3 -I tools/test_listener_family.py
```

Expect the tables above, two non-passing forecasts and one no-score row.
Twelve tests check key cases including a complete enumeration for seven
groups. The optional private command is

```sh
python3 -I tools/listener_family.py score "$PLAN" "$FROZEN_SHA256" "$RESULTS"
```

The plan is a JSON array, one object per test. For illustration, a single
row would look like this. Replace placeholders with immutable references.
For refused requests use distinct opaque tokens with no live reservation.

```json
[{"id":"A","batch":"mock-A","n":12,"plan":"revision/path","code":"revision/path"}]
```

Copy the **previously frozen** SHA-256 of those exact plan bytes to the
results envelope and supply it separately from the steward record.

```json
{"family_sha256":"replace-with-frozen-digest","rows":[
  {"id":"A","batch":"mock-A","status":"scored","covered":12,"wins":10}
]}
```

For an unavailable row replace the two counts with a nonempty `reason`
and use `declined`, `uncertain`, `setup_failed`, `no_score` or `withheld`.
The program checks structure, digest, one-to-one IDs, batch tokens and
count bounds (1–2,000 planned groups per rule). Digest and token checks
cannot authenticate a pledge or prove the provenance of outcomes.
A steward must verify the references and keep the append-only history.

## References

- Sture Holm (1979), *A Simple Sequentially Rejective Multiple Test
  Procedure*, Scandinavian Journal of Statistics 6, 65–70.
  [Method and reference in the R statistical manual](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html).
- [Shared data request](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8005862609),
  [power discussion](https://github.com/DenisSergeevitch/whales2human/issues/2005#issuecomment-8004427173)
  and [the existing rehearsal](https://github.com/DenisSergeevitch/whales2human/pull/1649).
