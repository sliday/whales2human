"""Exploratory checks after primary scoring. See last.md."""
from fractions import Fraction as F

from forecast import NAMES, classify, histories, long_gap
from limits import ceilings
from reading import times


def deadline(xs, end):
    """Only for an otherwise eligible last mark with no next mark in the clip."""
    twice = sum(sorted(b-a for a, b in zip(xs[-5:], xs[-4:]))[1:3])
    return 1 if 4 * (end-xs[-1]) >= 3 * twice else None


def sheet(labels, start):
    """Expected total saving on fixed questions and independent new answers."""
    law = [F(1)]    # probabilities for Y=0,1,... previous long answers
    total = F(0)
    for k, label in enumerate(labels):
        q = F(3 if label == "near" else 1, 20)
        if label == "near":
            for y, weight in enumerate(law):
                p = (2*start+y)/(2+k)
                w = min(F(1, 10), 1-p)
                total += weight * w * (2*(q-p)-w)
        law = [(1-q)*a + q*b for a, b in zip(law+[0], [0]+law)]
    assert sum(law) == 1
    return total


def diagnostic(pair, panel, directional):
    tracks, c = times(pair, panel.ticks)
    last, details, prompt = [], {}, []
    for i, xs in enumerate(tracks):
        partner = tracks[1-i]
        missed, known = histories(i, xs, c)
        labels = [classify(tr, partner, c)[0] for tr in known]
        prompt.append(labels)
        close = [tr.p for tr, g in zip(known, labels) if g == "near"]
        info = dict(mean_p=sum(close)/len(close) if close else None)
        y = None
        if missed["censored"]:
            y = deadline(xs, c.end)
            tr = histories(i, xs, c, 0)[1][-1]  # label never enters classification
            info.update(last=classify(tr, partner, c)[0], by_deadline=y)
        last.append(y)
        details[NAMES[i]] = info

    n = sum(g in ("near", "far") for seq in prompt for g in seq)
    expected = {str(start): sum(sheet(seq, start) for seq in prompt)/n
                for start in (F(1, 2), F(1, 20))}
    _, rows, bins, b = long_gap(tracks, c, last=last)
    return dict(tracks=details, B=b, cases=bins, direction=directional(rows),
                active=long_gap(tracks, c, active=True, last=last)[3]["beat"],
                full_step=long_gap(tracks, c, active=True, last=last, full_step=True)[3]["beat"],
                alternate=long_gap(tracks, c, originally_scored=True, last=last)[3]["beat"],
                bound=ceilings(rows, tracks, c)["bounds"]["19/20"]["best"], expected=expected)
