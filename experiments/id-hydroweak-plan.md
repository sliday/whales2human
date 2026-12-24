# Does subthreshold B audio retain a time-localized waveform match?

Local follow-up to hydropool. #2153 examined already linked pulses
and stationary response, #2155 ranked detected peaks, and #2156
measured adjacent events. Here look below the B candidate threshold
without promoting a new candidate or attempting blind retrieval.

Use all six later files on the frozen #2154 grid and the fixed
deployment offset only. Primary queries are hydropool's 334 May and
143 June below-threshold cases, including 28 May offers and zero
June offers. Use shifts −500, −250, +250 and +500 ms with exactly
the same below-threshold rule at each shifted center. Require at
least one usable control. Report exclusions and repeat on complete
sets of four controls. No replacement or fitted offsets.

For each query take the 480-sample filtered A cut from −96
through +383 at 48 kHz. Score the maximum absolute Pearson
correlation over all 289 starts of the B cut within ±144 samples
of the target. No peak or amplitude weighting. Repeat this search
at each shifted center. Average differences and win fractions
(half for ties) over controls within query, then queries within
file, then files within date. Show query-weighted results too,
offer subsets, individual files and each date omission.

As a positive timing control use fixed linked queries with all
four time shifts regardless of shifted height, reporting their
different selection rule. To probe shared background, repeat
the primary comparison with both cuts 30 ms earlier on the same
queries and same shifted subset, retaining original eligibility.
Require positive mean matched-minus-shifted and greater difference
than the earlier cuts on each date and after dropping each file
where comparisons remain. Report sign consistency over files.
No significance claim from repeated peaks or separate channels.
Conditional alignment is supplied. An excess need not identify a
physical event, a digital copy, a whale or a useful retrieval rule.
