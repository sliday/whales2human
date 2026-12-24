"""One row a minute for each tag: depth, pitch, regular clicking and buzzes (S148M, and S160W for 2019)."""
import warnings

import numpy as np
import rdata

SOUND = {"PAS_mf", "HPAS", "HPAS_ds", "NS", "PB_KWM", "PB_BBN"}      # sonar, silent passes, killer whales, noise


def s148m(path):
    """Tag -> table. Clock in seconds after the tag went on. A minute without a buzz count had no usable sound."""
    m, out = frame(path), {}
    for w, g in m.groupby("Tag_ID"):
        v = lambda c: g[c].to_numpy(float)
        out[str(w)] = dict(t=v("sfromtot"), z=v("depth_first"), pitch=v("pitch_mean"), clicking=v("RC_prop"), buzz=np.nan_to_num(v("nBUZZ")),
                           heard=~np.isnan(v("nBUZZ")), session=np.array([str(x) in SOUND for x in g["Session"]]), utc=v("Start_UTC")[0] - v("sfromtot")[0])
    return out


def s160w(path):
    """Tag -> table of 2019. There is no pitch and no regular clicking. Clock in seconds, UTC."""
    m, out = frame(path), {}
    for w, g in m.groupby("ind"):
        v = lambda c: g[c].to_numpy(float)
        no = np.full(len(g), np.nan)
        out[str(w)] = dict(t=v("datetime"), z=v("depth_first"), pitch=no, clicking=no, buzz=np.nan_to_num(v("BUZZ_pres")), heard=~np.isnan(v("BUZZ_pres")),
                           session=np.zeros(len(g), bool), utc=0.)
    return out


def frame(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rdata.read_rda(path)["mtab"]


def shift(T, x, y, guess, span, step=1, least=.2):
    """Seconds to add to the clock of the table so that its depths lie on the drawn curve: smallest middle difference."""
    best = (np.inf, 0)
    for d in np.arange(guess - span, guess + span + step, step):
        q = T["t"] + d
        ok = (q >= x[0]) & (q <= x[-1])
        if ok.mean() >= least:
            best = min(best, (np.median(abs(np.interp(q[ok], x, y) - T["z"][ok])), d))
    return best
