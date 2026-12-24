"""Post hoc level sweep. The frozen detector and original scores stay unchanged."""
import hashlib
from pathlib import Path
import runpy
import subprocess
import sys

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt


# Read the local implementation without running its main block.
detect = runpy.run_path(str(Path(__file__).with_name('test.py')))['detect']
pins = {60000: '04e75c4331cd52ff1dc3bf1b1ea9f1b675256dcac246c95d89f0b04cb4209636',
        96000: 'da17d763268a7f7387e2df9242e61693e4a5dcd219d22d4c8faf43a941707801'}


def threshold_check(rate, x):
    # Diagnostic only. Replicate the two competing thresholds on this mix.
    sos = butter(3, [1800, 16000], btype='bandpass', fs=rate, output='sos')
    y = sosfiltfilt(sos, x - x.mean())
    power = uniform_filter1d(y*y, round(.0005*rate))
    floor, cap = np.median(power)*10**1.2, power.max()*10**-2.8

    def peak(ms):
        return max(power[rate*(ms-5)//1000:rate*(ms+5)//1000+1])

    outer = max(peak(440), peak(560))
    return (cap >= floor, 1000*np.argmax(power)/rate,
            10*np.log10(power.max()/outer), 10*np.log10(peak(500)/max(cap, floor)))


def trial(rate, bg, amp, pulse, loss):
    x = bg.copy()
    h = len(pulse)//2
    for ms in (440, 500, 560):
        i = rate*ms//1000
        x[i-h:i+h+1] += pulse*amp*(10**(-loss/20) if ms == 500 else 1.)
    times = np.asarray(detect(rate, x))
    left, right = [np.flatnonzero((times >= t-.005) & (times <= t+.005))
                   for t in (.440, .560)]
    gap = None if len(left)!=1 or len(right)!=1 else int(right[0]-left[0] == 1)
    return gap, x


def sweep(path, rate):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pins[rate]
    raw = subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-f','f32le','-'])
    signal = np.frombuffer(raw, dtype='<f4').astype(float)
    assert len(signal) == 30*rate+1
    k, h = rate//200, round(.003*rate)
    j = k + np.argmax(abs(signal[k:rate-k]))
    source = signal[j-h:j+h+1]
    pulse = source*np.hanning(len(source))
    pulse /= max(abs(pulse))
    # Fraction of two-sided spectral energy. Pad to 1 s for integer Hz bins.
    spec = abs(np.fft.fft(pulse, n=rate))**2
    share = 2*sum(spec[1800:16001])/sum(spec)
    print(rate,'Hz window mean',round(source.mean(),6),'in-band %',round(100*share,5))
    backgrounds = {}
    for sec in range(1,30):
        bg = signal[sec*rate:(sec+1)*rate]
        rms = np.sqrt(np.mean(bg**2))
        times = detect(rate,bg)
        if rms and not any(.435<=t<=.565 for t in times):
            backgrounds[sec] = bg,rms
            if rate == 96000 and sec == 13:
                print('second 13 closest original pick to 560 ms',round(1000*min(times,key=lambda x:abs(x-.56)),3))
    amps = [rms*10**1.5 for bg,rms in backgrounds.values()]
    print('eligible',len(amps),'median injected peak at +30 dB',round(np.median(amps),4))
    print('dB paired gaps_at_0 gaps_at_18 added_pp missing_pair peak_limit_at_18')
    for level in (24,27,30,33):
        paired, missing, diagnostics = [], [], {}
        for sec,(bg,rms) in backgrounds.items():
            amp = rms*10**(level/20)
            a,_ = trial(rate,bg,amp,pulse,0)
            b,x = trial(rate,bg,amp,pulse,18)
            if a is None or b is None:
                missing.append(sec)
                continue
            paired.append((a,b))
            diagnostics[sec] = threshold_check(rate,x)
        a,b = np.sum(paired,axis=0)
        print(level,len(paired),a,b,round(100*(b-a)/len(paired),1),missing,
              sum(int(d[0]) for d in diagnostics.values()))
        if level == 30 and rate == 60000:
            for sec in (5,9,26):
                _,time,ratio,margin = diagnostics[sec]
                print(sec,'peak_ms',round(time,2),'max/outer_dB',round(ratio,2),
                      'middle_margin_dB',round(margin,2))


if __name__ == '__main__':
    for name, rate in zip(sys.argv[1:], pins, strict=True):
        sweep(Path(name),rate)
