"""After the score: the same with tracks whose clicks are even, see gulf-pace/dolphins.py.   python3 even.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "gulf-pace"))
import dolphins  # noqa: E402
import pace  # noqa: E402

pace.Gulf = dolphins.Even
import join  # noqa: E402

join.score(join.Data())
