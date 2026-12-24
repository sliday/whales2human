# Where do unlinked offers disappear?

Post hoc after hydrocontext's 28 unlinked offers among 36 in May.
#2154 checked local offsets and shifted links on the raw spectrum.
#2153 examined waveform lag on existing matches. Here trace the
first failed detection stage for fixed earlier-peak normalized
offers and quantify dependence on extrapolating early clock offsets.
Only six #2154 later windows. No new ranking or threshold tuning.

Use all 638 first-device queries and exactly the frozen 36 May and
28 June offers. At the #2149 offset and ±3 ms inclusive, count
a linked winner, a linked alternative that lost in ranking, or
no candidate. For each missing candidate inspect local maxima
on absolute filtered B before the unchanged detector. Separate
no maximum, below the existing eight robust-sigma cutoff, and
above cutoff but lost to 50 ms suppression. Flag any outside
search extent. No claim a nearby maximum is the same event.

Check #2154 local clock estimates on seconds 3–17 of the first
20 s only. Also estimate offsets independently on 3–10 and
10–17 with the same normalized envelope correlation over ±2 s.
Interpolate linearly through these midpoint offsets and extrapolate
to each query, rounding to the nearest sample. Report peaks and
apparent drift even if implausible. Never refit on search windows.
A link is stable if the exact same candidate is present under all
three clocks. Separate stable absence, disagreement and missing
coverage. Report nearest distances. For each clock compare ±250
and ±500 ms shifted references, chosen to remain inside the
candidate search buffer for the known deployment offsets.

Show fixed and shifted totals by file, date, all versus offered,
and the ceiling if selection among the same candidates were perfect
with the same query set. Distinguish zero clock support from no
physical counterpart. Offsets can reflect propagation, clipping
and background changes. No caller attribution or device accuracy
claim from these repeated windows.
