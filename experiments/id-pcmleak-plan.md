# Can the other 131 crops bridge labelled blocks across chronological folds?

#2144 constructed clocks via all 362 clips, with a stricter overlap
criterion than #2141. Pcmchallenge found all 69 original direct
labelled edges at a 1,102-sample threshold. Those counts alone do
not determine whether paths through the 131 other clips create
new dependencies. No new identity labels will be inferred.

- Freeze varying exact PCM runs from pcmchallenge. At thresholds
  1,102, 2,205 and 4,096 samples compare components on the 231
  alone to projection after closure on all 362. Also check every
  distinct run length as an inclusive threshold to bound bridges
  between the fixed thresholds. Count labelled pairs joined by
  extra paths, mixed-date groups, labelled candidates sharing a
  component with other crops, and splits versus #2141. Verify the
  2,205 partition against the actual #2144 clock.
- For each original #2221 date and omission replay metadata only.
  Preserve the 144 natural and 305 masked query occurrences.
  Count train and query rows tied across the date split, and any
  historical rows still connected to a deliberately excluded
  historical label. Compare hypothetical purges and training
  component memberships with #2141. Separate losses of old edges
  at larger thresholds from additions through extra clips.
- For the widest inclusive envelope, keep every #2141 edge plus
  every 1,102-sample connection via additional clips. Only if it
  introduces new dependencies will a model follow-up be justified.
  No extrapolation to shorter, processed or unobserved recordings.
