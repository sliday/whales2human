"""PYTHONPATH=tools/s06_path python PROGRAM.py ...   every Python process then reads repaired records of S06, child processes too. See tools/s06.md."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
try:
    import s06
    s06.patch()
except ImportError:                                                    # no SciPy here, so nothing to repair
    pass
