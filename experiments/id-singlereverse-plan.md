# Does earlier forward singleton calibration survive reversing the instruments?

Blind reverse singleton check. Prior #1631 and weaksingle tested 384
queries against 705. Singlehistory's previous-date singleton cutoff
increased recall but added errors. Weakreverse (c004fbcd1) reconstructed
705 queries in multi-link windows. This check is restricted to exactly
one reverse link on all original transfer and interior files, excluding
the six clock screen pairs. No reverse singleton outcomes examined.

Use the same 20 s blocks from #1631, offset minus 51 s on 705. Verify
the forward singleton query sample and label inventory against weaksingle.
Reverse early links from scratch using 705 on [2,7) and 384 on [0,10)
and the same unique partner and lag rules. For 705 queries at [12.02,16)
require a pooled 384 mark within ±160 frames. Use #2327 winner correlation
with 705 template and 384 search cut. No rival or mask.

Primary cutoff for each date is the frozen median of all strictly earlier
forward singleton timing offers on both panels, as in singlehistory.
Verify against saved thresholds. Never use any reverse waveform to
calibrate that cutoff. Secondary cutoff uses only strictly earlier
reverse singleton offers. Exclude current date, every truth label
and any dependence on whether an earlier call passed review. No history
means refusal. No model selection or quota changes.

Report initial timing and review hits, losses, outside offers and
rejections, dates and omissions, cold starts, and counts on files and
blocks also contributing forward singleton queries. Within each panel
require at least 90% precision, 30% represented recall and at most
5% outsider acceptance overall and after each supported date omission.
Compare the two calibrations descriptively. File overlap precludes
independent validation. Source identities remain unknown.
