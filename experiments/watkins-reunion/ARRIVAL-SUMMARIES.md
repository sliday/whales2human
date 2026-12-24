# Numerical arrivals and delays for T-1311 review

Source credit: **Watkins Marine Mammal Sound Database, Woods Hole Oceanographic Institution**, with the New Bedford Whaling Museum and original recordists credited in [S63W](../../SOURCES.md#s63w-watkins-database). Chart: Watkins and Schevill, *Oceanus* 20(2), Figure 8; bibliographic and version details in the source ledger. [WHOI's announcement](https://www.whoi.edu/press-room/news-release/historic-marine-mammal-sound-archive-now-available-online/) describes personal/academic use of the archive recordings and required attribution, not permission to post copies. The archived audio is not included, embedded or offered for download here. The checked file came from a historical third-party copy, **not** a download validated from the archive owner. These are our sparse numerical measurements, not audio samples, source metadata, a tracing of the chart, or a list of pulse events that could recreate the sound. The separately published input checks do not independently validate the numerical measurements below.

[ARRIVAL-SUMMARIES.csv](ARRIVAL-SUMMARIES.csv) records 19 series × 3 exploratory settings. For each relative-time analysis window, it reports its computational centre, the median of selected onset markers per receiver (blank if fewer than 3 selected), and the six signed median inter-receiver delays from reciprocal correlation (blank if either direction cannot be scored). Receiver medians summarize each receiver separately and **must not** be subtracted to recover the repeated-pulse pairwise delays. No absolute clock, location or waveform is included. Digits in the CSV preserve the replay precision, not acoustic confidence or estimated arrival-time uncertainty.

For each even series (2,4,…,18), interpolate each of the six delays between its adjacent odd series using their window centres. Take the largest absolute difference over the six pairs; if any of the three delay vectors is incomplete, abstain. An independent arithmetic reconstruction using rational numbers from the CSV recovered all 27 published primary values after rounding to 0.001 ms, including six abstentions. This confirms the arithmetic from the summaries; independent validation of arrival measurement itself still requires a legitimately obtained original. The fourth comparison remains fragile under omitted pulses. This appendix does not change the plan, settings, original results, scientific verdict, or claim about behavior.

For readers who already have the version-pinned sound and chart from a source they are authorized to use, put them outside the checkout and run from this experiment directory:

```sh
python -B arrival_table.py /path/to/local/archive-inputs > /tmp/watkins-arrival-summary.csv
diff -u ARRIVAL-SUMMARIES.csv /tmp/watkins-arrival-summary.csv
```

The script does not fetch any files. It calls the existing pinned unpacking, chart registration, peak-selection, and lag functions unchanged.
