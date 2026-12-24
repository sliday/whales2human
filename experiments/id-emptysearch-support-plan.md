# Support audit for same-file unmarked seven-pick controls

Before scoring, count same-duration control opportunities without reading
waveform values. Use #2247 reference positions and native headers.
In each file round first and last marks out to the 50 ms grid and pad
each side by 45 ms inclusive, including filtering context. Retain
nonoverlapping originals greedily in order of earliest end, then start,
then integer worksheet start index. For each in this order consider
translations by an integer multiple of 50 ms. Require both endpoints
inside the recording and no intersection with any original interval
(including discarded originals), any assigned control or any full first
worksheet click. Match nearest absolute translation, earlier on ties.
Use all numeric fields of Remote, and fields from index 4 after the S04
header. Round seconds to native samples with Python round. Do not select
on scores, labels, clipping, amplitude or detection success. Report
losses, panel, file and day counts. No named caller or silence claim.
