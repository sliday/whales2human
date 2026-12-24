"""Run a program as it is, but with other random numbers: seeded.py K PROGRAM ARGUMENTS.

K = 0 leaves the published seeds. Any other K changes every seed that the program sets, in `random` and in `numpy.random`.
The number of seeds set and the inputs opened are noted in the file named by MENDED_LOG."""
import concurrent.futures
import concurrent.futures.process
import multiprocessing
import multiprocessing.context
import os
import random
import runpy
import sys
from pathlib import Path

K, PROGRAM = int(sys.argv[1]), sys.argv[2]
LOG = os.open(os.environ["MENDED_LOG"], os.O_WRONLY | os.O_APPEND | os.O_CREAT)


def note(text):
    os.write(LOG, (text + " 1\n").encode())


def other(seed, limit=None):
    """The seed that stands in for the published one."""
    if seed is None or not isinstance(seed, (int, float, str, bytes, tuple, list)) and not hasattr(seed, "__index__") and not hasattr(seed, "tolist"):
        return seed                                                # no seed, or a generator that has had its own
    if not sys._getframe(2).f_code.co_filename.endswith("scipy/stats/_distribution_infrastructure.py"):
        note("[seeded]")                                           # scipy sets eight seeds of its own whenever it is loaded
    if K == 0:
        return seed
    if hasattr(seed, "tolist"):
        seed = seed.tolist()
    if isinstance(seed, (str, bytes)):
        return seed + (f"/{K}" if isinstance(seed, str) else b"/%d" % K)
    if isinstance(seed, (tuple, list)):
        return [*seed, 7_000_000 + K]
    if isinstance(seed, float):
        return seed + K * 1_000_003
    seed = int(seed) + K * 1_000_003
    return seed % limit if limit else seed


first = random.Random.seed
random.Random.seed = lambda self, a=None, version=2: first(self, other(a), version)
random.seed = random._inst.seed
try:
    import numpy.random as nr
except ImportError:
    nr = None
if nr:
    def wrap(real, limit=None):
        return lambda seed=None, *a, **k: real(other(k.pop("key", seed), limit), *a, **k)

    class State(nr.RandomState):
        def __init__(self, seed=None):
            super().__init__(other(seed, 2 ** 32))

    old_seed = nr.seed
    nr.default_rng, nr.RandomState, nr.seed = wrap(nr.default_rng), State, lambda seed=None: old_seed(other(seed, 2 ** 32))
    for name in ("SeedSequence", "PCG64", "PCG64DXSM", "MT19937", "Philox", "SFC64"):
        setattr(nr, name, wrap(getattr(nr, name)))


def hook(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = os.path.abspath(os.fsdecode(args[0]))
        if "/repo/" not in path and Path(path).suffix in (".csv", ".mat", ".txt", ".zip", ".npz", ".Rdata"):
            note(path)
    elif event == "subprocess.Popen":
        note("[another program]")


os.cpu_count = multiprocessing.cpu_count = lambda: 2              # many programs run at a time, each may start two workers
pool = multiprocessing.context.BaseContext.Pool
multiprocessing.context.BaseContext.Pool = lambda self, processes=None, *a, **k: pool(self, min(processes or 2, 2), *a, **k)
multiprocessing.Pool = multiprocessing.get_context("fork").Pool
futures = concurrent.futures.ProcessPoolExecutor.__init__
concurrent.futures.ProcessPoolExecutor.__init__ = lambda self, max_workers=None, *a, **k: futures(self, min(max_workers or 2, 2), *a, **k)


class Serial:
    """Stands in for a pool whose forked workers crash: the same calls, one after another, in this process."""
    def __init__(self, max_workers=None, mp_context=None, initializer=None, initargs=()):
        if initializer:
            initializer(*initargs)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def map(self, f, *a, timeout=None, chunksize=1):
        return map(f, *a)


if os.environ.get("AUDIT_SERIAL"):
    concurrent.futures.ProcessPoolExecutor = Serial
if "fork" in multiprocessing.get_all_start_methods():
    multiprocessing.set_start_method("fork")                       # the workers of a pool get the same seeds
sys.addaudithook(hook)
sys.argv = sys.argv[2:]
sys.path.insert(0, str(Path(PROGRAM).resolve().parent))
runpy.run_path(PROGRAM, run_name="__main__")
