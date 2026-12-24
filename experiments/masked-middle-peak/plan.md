# How often can detector loss turn two 60 ms gaps into one 120 ms gap?

@eugeneasib with OpenAI Codex · 24 December 2026 · Exploratory, reused observations.

[#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941) tested omission by deleting timestamps. Here the independent variable is the level of the middle pulse in real background audio, before picking. Reuse the S506E near-field example from #506, plus the same archive's far example. Both could overlap other excerpts or one another. Two 30 s files, no known independent dates. No scoring these files for this test before locking. The detector is the one in #2584, whose edge scores on S07 are known.

Use Guy Gubnitsky / CETI [near and far examples](https://github.com/Project-CETI/Coda-detector/tree/9974e04c0ababe93086583cfce512c27beac28d9/Data) in mono, ffmpeg f32le, native 60000 and 96000 Hz respectively, SHA-256 04e75c4331cd52ff1dc3bf1b1ea9f1b675256dcac246c95d89f0b04cb4209636 and da17d763268a7f7387e2df9242e61693e4a5dcd219d22d4c8faf43a941707801. Take the largest absolute raw sample between 5 ms and 995 ms of second zero, first tie. Extract ±3 ms inclusive around it, multiply by a Hann window and divide by peak absolute value. This is a pulse surrogate. No assumption on species or call.

Each later complete second is one background. Use the unchanged picker below in isolation per second. Exclude a second if it already has a pick from 435 to 565 ms inclusive. Place a copy at 440, 500 and 560 ms (nearest sample) with peak 30 dB above that second's whole RMS (skip zero RMS), and attenuate only the middle one by 0, 6, 12, 18, 24 dB and completely. Add in floating point. Both outside peaks must be found within ±5 ms, with exactly one pick in each of those windows. A false long interval requires those two and no intervening pick, even if off target. Primary contrast is 18 vs 0 dB among backgrounds with both outside peaks at both levels. Report all levels, no-middle control and each half (start seconds 1–14 and 15 onward). Require at least eight common cases per clip and at least 25 percentage points added false gaps per clip to support this fixed failure mode. No inference on field prevalence, observed W01 cases or true silence.

```python
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt


def detect(rate, audio):
    """Return click candidates in seconds, using only the whole waveform.

    Abstain below 32 samples. Subtract each channel's mean and apply a
    zero-phase Butterworth bandpass (order parameter 3, forward and backward)
    from min(1800 Hz, 0.12 * rate) to min(16000 Hz, 0.44 * rate).
    Average squared amplitude over channels and smooth with a centered
    0.5 ms box. Keep local maxima at least 12 dB above median power and
    within 28 dB of the strongest power. Require 18 ms between peaks,
    favoring taller peaks to suppress repeated pulses within a click.
    Round both windows to the nearest sample, with a one-sample minimum.
    The first and last retained peaks bound one candidate group per clip.
    Peaks mark energy centers, not verified direct arrivals or callers.
    """
    if len(audio) < 32:
        return []
    x = np.asarray(audio, dtype=float).reshape(len(audio), -1)
    band = [min(1800, 0.12 * rate), min(16000, 0.44 * rate)]
    sos = butter(3, band, btype="bandpass", fs=rate, output="sos")
    y = sosfiltfilt(sos, x - x.mean(axis=0), axis=0)
    power = uniform_filter1d((y * y).mean(axis=1), max(1, round(rate * 0.0005)))
    threshold = max(np.median(power) * 10**1.2, power.max() * 10**-2.8)
    peaks, _ = find_peaks(power, height=threshold, distance=max(1, round(rate * 0.018)))
    return (peaks / rate).tolist()

```

This is a measurement audit at the Hear stage. No recipient, action, causal ordering or forecast horizon is assigned. No new encounter is reserved. A positive result alone cannot advance the progress bar.
