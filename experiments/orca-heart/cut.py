"""Keeps what is needed of a file of Zenodo 13308835. Usage: cut.py FILE.mat OUT.npz"""
import sys

import numpy as np
import scipy.io

m = scipy.io.loadmat(sys.argv[1])
np.savez(sys.argv[2], fs=float(np.squeeze(m["fs"])), **{k: np.asarray(m[k], "f4") for k in ("A", "Aw", "M", "p", "pitch", "roll")})
