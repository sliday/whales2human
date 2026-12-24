"""The network of Bermant et al. 2019, rebuilt (plan.md, sections 9 and 10).
net.py CSV same      fitted and scored on the same codas, seeds 0-2
net.py CSV shuffled  the same with names shuffled between blocks, seeds 0-9
net.py CSV days      one date left out at a time, seed 0
"""
import os, sys
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
import numpy as np
import keras
from keras import layers
import core


def base(X, y, seed):
    keras.utils.set_random_seed(seed)
    m = keras.Sequential([keras.Input((8, 1)), layers.LSTM(256, return_sequences=True), layers.LSTM(256),
                          layers.Dense(1, activation='sigmoid')])
    m.compile(loss='mse', optimizer='adam')
    m.fit(X[..., None], y, epochs=20, shuffle=False, batch_size=32, verbose=0)
    return m.layers[0].get_weights()


def whale(first, X, y, seed):
    keras.utils.set_random_seed(seed)
    x = keras.Input((8, 1))
    frozen = layers.LSTM(256, return_sequences=True, trainable=False)
    h = layers.LSTM(256)(frozen(x))
    m = keras.Model(x, layers.Dense(2, activation='softmax')(layers.Dense(256, activation='relu')(h)))
    frozen.set_weights(first)
    m.compile(loss='categorical_crossentropy', optimizer=keras.optimizers.Adam(1e-2), metrics=['accuracy'])
    m.fit(X[..., None], np.eye(2)[y], epochs=50, shuffle=True, batch_size=32, verbose=0)
    return lambda Z: m.predict(Z[..., None], verbose=0).argmax(1)


def main(path, mode):
    rows = core.read(path)
    two = core.pair_rows(rows)
    names, block = core.blocks_of(two)
    real = core.design(names)[0]
    X = np.array([core.vector(r['ici']) for r in two])
    y = real[block]
    full = np.array([[0.0] + core.vector(r['ici']) for r in rows])   # place 0 is never used
    if mode in ('same', 'shuffled'):
        pick = np.random.default_rng(123).permutation(len(rows))[:round(.9 * len(rows))]
        for seed in range(3 if mode == 'same' else 10):
            if mode == 'same' or seed == 0:
                first = base(inputs(rows, pick), full[pick, 8], seed)
            t = y if mode == 'same' else core.some(names, 1, np.random.default_rng(seed))[0][block]
            right = (whale(first, X, t, seed)(X) == t).mean()
            print(f'{mode} names, seed {seed}: {right:.4f} right on the {len(t)} codas it was fitted to; '
                  f'larger name has {max(t.mean(), 1 - t.mean()):.3f} of them', flush=True)
        return
    days = np.array([r['day'] for r in two])
    pick = [i for i, r in enumerate(rows) if r['day'] not in set(days)]
    first = base(inputs(rows, pick), full[pick, 8], 0)
    said = np.zeros(len(two), int)
    for d in sorted(set(days)):
        out = days == d
        said[out] = whale(first, X[~out], y[~out], 0)(X[out])
    n = np.bincount(block)
    share = np.bincount(block, said == y) / n
    keep = n >= core.MIN_BLOCK
    s = (share[keep & (real == 1)].mean() + share[keep & (real == 0)].mean()) / 2
    print(f'base network fitted on {len(pick)} codas of other dates')
    for (w, d), k, v in zip(names, n, share):
        print(f'{w} {d} {k:4d} {v:.3f}' + ('' if k >= core.MIN_BLOCK else '  not scored'))
    print(f'S_net {s:.4f}   share of codas right {(said == y).mean():.4f}')


def inputs(rows, pick):
    """Places 1 to 8 of the nine-place vector; place 9, the last interval, is the target."""
    out = np.zeros((len(pick), 8))
    for k, i in enumerate(pick):
        ici = rows[i]['ici']
        j = next((q for q, v in enumerate(ici) if v == 0), 8)
        nine = [0.0] * 9
        nine[9 - j:] = ici[:j]
        out[k] = nine[:8]
    return out


if __name__ == '__main__':
    main(*sys.argv[1:3])
