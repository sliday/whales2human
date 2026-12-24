# Which click inherits a competing arrival as a pulse interval?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

If the second arrival is read as another pulse of the first click, the earlier mark should match their separation more often than the later one.

[The earlier audit](../../theories/failed/marker-crossing.md) found that 17 of 70 nonwearer readings resembled a nearby click separation on overlapping Dominica tags. Compare both ends of the **same** separation. A forward reading error predicts a match on the leading click. Background resemblance, and an error tied to the nonwearer field regardless of order, need not.

On each retained tag reconstruct clicks of every Focal = 0 or 1 row with a finite TsTo and integer 2–40 nClicks. Start at TsTo and add exactly the first nClicks − 1 ICIs in seconds, all finite and positive, otherwise discard the row. Use decimal timing, zero offsets. At each mark find its unique nearest opposite-Focal mark in absolute time across this tag. Drop ties. Keep each mutual nearest pair once with separation in (2, 10] ms, following the close band of #628. Veto if any third reconstructed mark is within 10 ms inclusive of either one, regardless of role. Require both corresponding IPI fields (one-based click indices) to be positive and finite in ms. Do not substitute another pair. Pairing is retrospective and independent of pulse values.

Compare both readings with the same separation. A hit is within 0.10 ms inclusive (#628). Score earlier hit minus later hit, averaged within each date, then equally over dates. To distinguish arrival order from Focal status also average separately by the earlier role, pooling pairs in each direction. Require at least 20 pairs over five dates and at least five pairs each way. With support, fail the directional prediction if the date effect is nonpositive or either pooled direction is nonpositive. Keep a candidate only at ≥0.10 date gain with positive gain in both directions and after deleting any date. Otherwise unresolved. A matched collision identifies neither a direct path nor a genuine pulse. The counts test a possible table error, not caller behavior.

## Source, overlap and verification

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project field data, retagged release aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. No separate table licence identified. Use `S19A/roles.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Verify bytes before parsing. No source rows distributed.

From the [encounter register](../../tools/encounters.csv) take one view per date, 2014-04-16 sw106a, 2014-04-24 sw114b, 2014-04-29 sw119a, 2015-03-02 sw061b, 2015-03-19 sw078a, 2015-03-26 sw085a and 2015-03-31 sw090a, also 2015-04-01 sw091a, 2015-04-07 sw097a, 2015-04-10 sw100a, 2016-04-12 sw103a, 2016-04-24 sw115b, 2016-05-12 sw133a and 2016-05-13 sw134a. Match Tag exactly. Exclude all other views, including the other archive, from the score. No fitting or held-out dates. Local labels are retrospective. Missing annotations cannot establish silence. The headers, first source examples and related studies were seen before this plan. The recordings are reused. No new outcomes for this comparison were calculated. This is one of six exploratory questions on overlapping catalogues. Any candidate remains descriptive.

Both commands use an external data directory `D`. Recount the central paired comparison independently. Print losses and date results and give the range on deleting one date, without treating correlated calls as independent trials.

```sh
python3 -I experiments/pulse-direction/run.py "$D/S19A/roles.csv"
python3 -I experiments/pulse-direction/check.py "$D/S19A/roles.csv"
```
