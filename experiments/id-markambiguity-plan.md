# Which original feature windows are uniquely determined?

The four-click study found that tied timing scores can pick different
detections. Here use the original 231 longer #1395 gallery crops,
including all estimated windows used in #2221. #2144 compared reuse
across records and #2203 moved cuts by fixed offsets. This audit asks
which alternatives already achieve the same optimum on one record.

1. Reconstruct the frozen #1011 detections and evaluate every allowed
   grid position per linked row, ±5 ms around 500 ms by 0.25 ms,
   scales 0.99/1/1.01, ±2 ms. Reproduce the #1399 lexicographic
   maximum in hit count, scale and offset. Check all chosen sample
   indices against #2144 and all 40 variables against #2221 inputs.
2. Count tied grid positions, distinct maps including missing slots
   and distinct sets of actual cut centers. Uniqueness requires one
   detection set regardless of grid ties. Count missing marks and
   changes to missing slots. Compare corresponding ordered centers
   between each optimum set and the current set. Report any change
   and shifts of ≥441 samples separately. Different detections may
   come from one physical pulse or reflections.
3. For each clip compare alternative autocorrelation peaks with the
   current peak, count changes and report maximum displacement. Show
   how many clips, components and dates remain after requiring a single
   set, by date and ID including 5560, 5703 and clip 161. Check the
   prior-day support for a cross-day positive plus a different ID as
   in #2198, natural and component-cleaned 5560 or 5703 masks. Keep
   original component membership fixed to avoid splitting shared audio.
   No refitting or inference about who emitted a pulse.
