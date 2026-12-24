"""Run one program with every random start moved and nothing else changed. Plan: plan.md, step 5.

python3 -I experiments/discovery-numbers/seeds.py K PROGRAM ARGUMENTS      K = 0 leaves the starts alone
Covers random.Random, random.seed, and numpy's default_rng, RandomState, random.seed, PCG64 and SeedSequence.
"""
import concurrent.futures as futures
import multiprocessing
import random
import runpy
import sys

K = int(sys.argv[1])


class InTurn:
    """Stand-in for a pool of workers. It does the same jobs one after another in this process, so that they see the
    moved starts, which workers started afresh would not."""
    def __init__(self, *_, initializer=None, initargs=(), **__):
        if initializer:
            initializer(*initargs)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None

    def map(self, f, jobs, *_, **__):
        return [f(x) for x in jobs]

    def imap(self, f, jobs, *_, **__):
        return (f(x) for x in jobs)

    imap_unordered = imap

    def starmap(self, f, jobs, *_, **__):
        return [f(*x) for x in jobs]

    def close(self):
        pass

    join = terminate = close


class Executor(InTurn):
    def map(self, f, *jobs, **__):
        return map(f, *jobs)

    def submit(self, f, *args, **more):
        done = futures.Future()
        done.set_result(f(*args, **more))
        return done

    def shutdown(self, *_, **__):
        pass


class Context:
    Pool = InTurn


multiprocessing.get_context = lambda method=None: Context
multiprocessing.Pool = InTurn
futures.ProcessPoolExecutor = Executor


def moved(x):
    if isinstance(x, bool) or x is None:
        return x                                   # no fixed start: the program differs between runs anyway
    if isinstance(x, int) or type(x).__module__ == "numpy":
        return int(x) + 1000003 * K
    return f"{x}|{K}" if isinstance(x, str) else x + b"|%d" % K if isinstance(x, bytes) else x


if K:
    plain, reseed = random.Random, random.seed

    class Moved(plain):
        def __new__(cls, x=None, *more):
            return plain.__new__(cls)

        def __init__(self, x=None):
            plain.__init__(self, moved(x))

    random.Random, random.seed = Moved, lambda a=None, version=2: reseed(moved(a), version)
    try:
        import numpy as np
        rng, old = np.random.default_rng, np.random.seed

        def words(x):
            if isinstance(x, (list, tuple, np.ndarray)):
                return [int(v) for v in x] + [K]
            return [int(x), K] if isinstance(x, (int, np.integer)) else x

        class PCG64(np.random.PCG64):              # still classes, since SciPy and pandas test for them
            def __init__(self, seed=None):
                super().__init__(words(seed))

        class RandomState(np.random.RandomState):
            def __init__(self, seed=None):
                super().__init__(moved(seed) % 2**32 if isinstance(seed, (int, np.integer)) else words(seed))

        class SeedSequence(np.random.SeedSequence):
            def __init__(self, entropy=None, **more):
                super().__init__(words(entropy), **more)

        np.random.default_rng = lambda seed=None: rng(words(seed) if not isinstance(seed, SeedSequence) else seed)
        np.random.PCG64, np.random.RandomState, np.random.SeedSequence = PCG64, RandomState, SeedSequence
        np.random.seed = lambda seed=None: old(moved(seed) % 2**32 if isinstance(seed, (int, np.integer)) else words(seed))
    except ImportError:
        pass
sys.argv = sys.argv[2:]
sys.path.insert(0, sys.argv[0].rpartition("/")[0])
runpy.run_path(sys.argv[0], run_name="__main__")
