# Can an error point back to the same event on the other recorder?

Post hoc audit. In the interior file pair starting at AMAR384
2019-11-01 21:06 UTC, a masked call at 384 sample 552032 selected
705 sample 5847435, also an accepted reverse outsider. Whether the
reverse selected the exact original mark remains to be checked.
Lagconflict tested uniqueness among same-direction predictions,
whereas waveform reciprocity in other studies used ungrouped
candidates. Here each direction has its own early links, timing gate
and pre-existing waveform decisions.

1. Audit both full competing-window inventories, using lagtag, weakangle
   and weakreverse. For every timing call reconstruct its selected
   nearest pooled event within ±160 samples of the issued seed's
   prediction. Never select by late receiving track, source, hit
   status or agreement of predicted labels. Require a unique nearest
   B sample. Flag ambiguous ties. Use exact integer file sample and
   file identity in both directions. No tolerance for a different
   event. Check original calls, including refusals and masks.
2. Start from every natural and masked timing call in each orientation.
   Require the receiving event itself to be an available reverse
   query with a unique row, then check whether its natural timing call
   returns to the exact starting sample. Show missing competing
   block, outside time gate, missing or ambiguous query, refusal,
   tie, different return and exact return. Keep missing support
   distinct from failed reciprocity. Report both timing-only and
   frozen per-file waveform half decisions without any quota refill.
3. For masked calls the main reverse check still uses natural decisions.
   Separately audit strict masked-to-masked returns only where both
   masked trials exist. These condition on true group availability.
   Count exact pairs once in a canonical 384/705 event ledger. Show
   both-correct, mixed and both-error outcomes with outsiders and masks
   separate. A reverse agreement cannot use its correctness in selection.
4. Keep transfer and interior apart. Show dates, calls lost among hits,
   unsupported and rejected errors. Any two erroneous calls returning
   to one another falsify a guarantee of correct attribution from
   reciprocity. The check is retrospective. The two signals and masks
   reuse automatic tracks and event times. Association with a B event
   is a timing convention, not a verified source or waveform maximum.
