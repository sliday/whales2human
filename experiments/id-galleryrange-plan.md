# Does one-per-day sensitivity depend on choosing the first clip?

Post hoc extension of galleryrare. Results for its first-clip
control are known. #2141 thinned selected histories under other
masks. Here vary every historical label-date scoring cell together,
leaving the original training and past-only folds intact. This is
a sensitivity analysis, with no population sampling interpretation.

Verify the full and first-clip controls for all 449 #2198 queries.
Keep the same component purge, fit, threshold, averages, single
date veto and query sets as galleryrare. Preassign each of the
231 clips in ascending numeric ID order one independent continuous
uniform key per realization. Use NumPy Generator PCG64 seed 2320,
2000 draws in row-major order. Select the smallest key among the
allowed clips of each earlier name and day, breaking ties by ID.
Reuse the same ordering for every query and mask, advancing only
when a mask has made the original choice unavailable. This is
uniform over eligible clips within each cell. Do not redraw when
deleting a gallery date for the veto.

Show natural and masked outputs separately before and after the
veto at their original .80 volumes. Count hits, all wrong calls,
wrong known, hidden and other absent, refusals, hits on 5703 and
false 5703 assignments. Report each schedule both complete and
dropping February 18 queries without refitting. Give min, 5th,
50th, 95th and max over draws (linear quantiles), full gallery and
first-clip values. Count draws with more errors and fewer hits
than full separately. No inference from draw count, selection of
a best draw, retuning or new metric of biological recognition.
