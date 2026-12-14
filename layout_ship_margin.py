"""First-order ship edge tolerances. Rank slight control offsets, then test the real curved path."""

import numpy as np

from canvas import T
from layout_air_response import SHIP, thrust


def fit():
    beats = np.array([41.61, 41.84, 42.2, 42.84, 43.59, 44.17, 44.86, 45.61, 46.17, 46.64, 46.664])
    t = np.array([v for b, d in SHIP for v in (b, b + d)]) * T * 1000

    def sample(x):
        y = thrust(beats, [(a / (1000 * T), (z - a) / (1000 * T)) for a, z in x.reshape(-1, 2)])
        return np.r_[y[:-1], y[-1] + (y[-1] - y[-2]) * 0.333 / 0.024]

    J = np.stack([(sample(t + d) - sample(t - d)) / 2 for d in np.eye(8)]).T
    hz = np.repeat([60.0, 75.0, 90.0, 100.0, 120.0, 144.0, 165.0, 240.0], 48)[:, None]
    phase = np.tile(np.arange(48) / 48, 8)[:, None]
    low = np.array([8, 10, 11, 15, 19, 18, 19, 23, 20, 27, 34])
    high = np.array([10, 12, 15, 17, 23, 25, 25, 23, 26, 34, 34])

    def score(v):
        dt = (np.round((t + v) * hz / 1000 + phase) - phase) * 1000 / hz - t
        err = dt @ J.T
        u = np.maximum(-err / low, err / high)
        worst = np.max(u, axis=1)
        return (
            np.max(u)
            + 0.6 * np.mean(np.partition(worst, -14)[-14:])
            + 0.2 * np.mean(worst)
            + 0.014 * np.linalg.norm(v)
            + 0.02 * np.max(np.abs(J @ v))
        )

    out = np.zeros(8)
    rng = np.random.default_rng(47)
    for k in range(12):
        x = np.zeros(8) if k == 0 else rng.integers(-2, 3, 8) * 0.75
        for _ in range(4):
            for j in rng.permutation(8):
                x = min(
                    [x] + [x + np.eye(8)[j] * (s - x[j]) for s in np.arange(-3, 3.1, 0.25)], key=score
                )
        if score(x) < score(out):
            out = x.copy()
    print("cost", score(np.zeros(8)), score(out), "edge offsets", out)
    print("onset and hold", [(b, a, z - a) for (b, d), (a, z) in zip(SHIP, out.reshape(-1, 2))])
    print("projected heights", np.round(J @ out, 1))


if __name__ == "__main__":
    fit()
