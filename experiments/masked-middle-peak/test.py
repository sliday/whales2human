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


if __name__ == '__main__':
    from pathlib import Path
    import hashlib
    import subprocess
    import sys

    for name, rate, sha in zip(sys.argv[1:], (60000,96000), (
            '04e75c4331cd52ff1dc3bf1b1ea9f1b675256dcac246c95d89f0b04cb4209636',
            'da17d763268a7f7387e2df9242e61693e4a5dcd219d22d4c8faf43a941707801'), strict=True):
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == sha
        raw = subprocess.check_output(['ffmpeg','-loglevel','error','-i',name,'-f','f32le','-'])
        signal = np.frombuffer(raw, dtype='<f4').astype(float)
        assert len(signal) == 30*rate + 1  # trailing sample is outside all complete seconds
        k, h = rate//200, round(.003*rate)
        j = k + np.argmax(abs(signal[k:rate-k]))
        pulse = signal[j-h:j+h+1] * np.hanning(2*h+1)
        pulse /= max(abs(pulse))
        trials = {}
        print(rate,'Hz. 1 = long gap, 0 = intervening pick, - = no valid pair')
        for sec in range(1, 30):
            bg = signal[sec*rate:(sec+1)*rate]
            amp = np.sqrt(np.mean(bg**2))*10**1.5
            if not amp or any(.435 <= t <= .565 for t in detect(rate,bg)):
                continue
            codes = ''
            for loss in [0,6,12,18,24,np.inf]:
                x = bg.copy()
                for center in [.440,.500,.560]:
                    n = round(rate*center)
                    gain = 10**(-loss/20) if center == .500 else 1
                    x[n-h:n+h+1] += pulse*amp*gain
                times = np.array(detect(rate,x))
                left, right = [np.flatnonzero((times >= t-.005) & (times <= t+.005))
                               for t in [.440,.560]]
                codes += ('-' if len(left)!=1 or len(right)!=1 else
                          str(int(right[0]-left[0] == 1)))
            trials[sec] = codes
            print(sec,codes)
        print('eligible',len(trials),'excluded',29-len(trials))
        for i,level in enumerate([0,6,12,18,24,'absent']):
            col = [v[i] for v in trials.values()]
            print(level,col.count('1'),'of',len(col)-col.count('-'))
        for lo,hi in [(1,29),(1,14),(15,29)]:
            joint = [v for sec,v in trials.items() if lo<=sec<=hi and '-' not in v[0]+v[3]]
            print(lo,hi,'matched',len(joint),'long 0/18 dB',*[sum(v[i]=='1' for v in joint) for i in (0,3)])
