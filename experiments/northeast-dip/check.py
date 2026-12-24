"""Independent angle and deviation calculation for a single minute."""
import numpy as np
from statistics import median


def angles(a, m, lag):
    left = a[5:-5]
    right = np.roll(m, -lag, axis=0)[5:-5]
    sin = np.linalg.norm(np.cross(left, right), axis=1)
    cos = np.einsum("ij,ij->i", left, right)
    values = (90-np.degrees(np.arctan2(sin, cos))).tolist()
    centre = median(values)
    return median(abs(t-centre) for t in values)
