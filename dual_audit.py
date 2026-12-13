"""Check the second duet directly against the serialized components of the route.
Independent approximate arcs allow the two balls to roll at different rates.
Sweep each icon through portals and receivers regardless of its intended role.
"""

from collections import Counter

import numpy as np

from layout import T, X, make

P, R = make(False)
BEATS = np.asarray([b for b, d in R.touches if 73 < b < 79.05])
DURATION = np.asarray([d * T for b, d in R.touches if 73 < b < 79.05])
assert BEATS.tolist() == [74, 75, 76, 76.625, 77.5, 78.25]
THINGS = [q for q in P.ob if 72.91 < X.beat(q[2]) < 79 and 0 <= q[3] <= 395]
CEILING = min(o[3] - 15 * o[129] for o in THINGS if o[1] == 146 and o[3] > 245)
DECKS = [q for q in THINGS if q[1] == 146 and 100 < q[3] < 195]
BOTTOM = min(q[3] - 15 * q[129] for q in DECKS)
TOP = max(q[3] + 15 * q[129] for q in DECKS)
SENSORS = [q for q in THINGS if q[1] == 901 and q.get(11)]
PORTALS = sorted([q for q in THINGS if q[1] in (1331, 12, 287, 286, 47, 745)], key=lambda q: q[2])
HAZARDS = [o for o in THINGS if o[1] in (742, 144)]
assert [q[1] for q in PORTALS] == [286, 1331, 287]
assert not any(q[1] in (1704, 1751, 1330, 1333, 3004, 141, 36, 84) for q in THINGS)
assert len(SENSORS) == 4 and CEILING == 247 and TOP == 169 and BOTTOM == 110
SPEED = (X(75) - X(74)) / T
V0 = 11.18 * 60


def extent(o):
    return (15 * o.get(128, 1) * o.get(32, 1), 15 * o.get(129, 1) * o.get(32, 1))


def audit(offset, hold, seed, uncertain=False, trace=False):
    rng = np.random.default_rng(seed)
    n = len(offset)
    why = np.zeros(n, dtype=np.int32)
    labels = ["pass"]

    def bad(mask, label):
        labels.append(label)
        why[mask & (why == 0)] = len(labels) - 1

    def vary(lo, mid, hi):
        return rng.uniform(lo, hi, n) if uncertain else np.full(n, mid, float)

    ball = [vary(0.603, 0.64, 0.682) * vary(3100, 3168, 3230) for _ in range(2)]
    impulse = [vary(0.273, 0.30, 0.327) * V0 for _ in range(2)]
    portal = vary(14, 18.5, 24.0)
    reach = vary(40.0, 45.0, 51.0)
    pad = vary(11.6, 14, 15)
    randphase = rng.uniform(-0.5, 0.5, n)
    t = (BEATS[None, :] - 74) * T + offset * 0.001
    t = np.round(t * 240 + randphase[:, None]) / 240 - randphase[:, None] / 240
    duration = hold * 0.001
    swap, returning, meet, leave, meet2, leave2 = t.T
    bad((t[:, :-1] + duration[:, :-1] + 0.014 >= t[:, 1:]).any(axis=1), "press before release")

    def arrival(height, p=1):
        v = impulse[p]
        return (-v + np.sqrt(v * v + 2 * ball[p] * height)) / ball[p]

    def x_at(u):
        return X(74) + SPEED * u

    def t_at(x):
        return (x - X(74)) / SPEED

    split = t_at(PORTALS[0][2] - vary(10, 13, 18))
    bad(split + np.sqrt(2 * (CEILING - 30) / ball[1]) > swap, "initial ball still rising")
    bad(swap + arrival(CEILING - 30, 0) > returning, "P1 crossing not landed")
    bad(swap + arrival(CEILING - 30) > returning, "P2 crossing not landed")
    bad(returning + arrival(CEILING - 30) > meet, "partner not landed at third press")
    bad(meet + arrival(CEILING - 136 - 30) > leave, "ball misses first shelf")
    bad(leave + arrival(CEILING - 136 - 30) > meet2, "ball misses return roof")
    bad(meet2 + arrival(CEILING - 169 - 30) > leave2, "ball misses second shelf")
    for at in (meet, leave, meet2, leave2):
        on = np.zeros(n, dtype=bool)
        for q in DECKS:
            w, h = extent(q)
            on |= np.abs(x_at(at) - q[2]) <= w + 1
        bad(~on, "no center deck")
    # Sweep to the single-mode portal. Include initial ascent and all walls.
    tick = np.arange(-137, 580) / 240
    x = x_at(tick)
    ts = tick[None, :]

    def col(v):
        return np.asarray(v)[:, None]

    def arc(t0, p=1):
        dt = np.maximum(0, ts - col(t0))
        return dt * col(impulse[p]) + 0.5 * dt * dt * col(ball[p])

    y0 = np.minimum(CEILING - 15, 15 + arc(swap, 0))
    y0 = np.where(ts >= col(returning), 13.75, y0)
    y0 = np.where(ts >= col(meet), BOTTOM - 13.75, y0)
    y0 = np.where(ts >= col(leave), 13.75, y0)
    y0 = np.where(ts >= col(meet2), 145 - 13.75, y0)
    y0 = np.where(ts >= col(leave2), 13.75, y0)
    y1 = np.minimum(CEILING - 15, 15 + 0.5 * np.maximum(0, ts - col(split)) ** 2 * col(ball[1]))
    y1 = np.where(ts >= col(swap), np.maximum(15, CEILING - 15 - arc(swap)), y1)
    y1 = np.where(ts >= col(returning), np.minimum(CEILING - 15, 15 + arc(returning)), y1)
    y1 = np.where(ts >= col(meet), np.maximum(136 + 15, CEILING - 15 - arc(meet)), y1)
    y1 = np.where(ts >= col(leave), np.minimum(CEILING - 15, 136 + 15 + arc(leave)), y1)
    y1 = np.where(ts >= col(meet2), np.maximum(169 + 15, CEILING - 15 - arc(meet2)), y1)
    y1 = np.where(ts >= col(leave2), np.minimum(CEILING - 15, 169 + 15 + arc(leave2)), y1)
    paths = [y0, y1]
    margins = {}

    def band(q, w):
        return np.abs(x - q[2]) < w

    def hit(y, q, hw, hh):
        sel = band(q, np.max(hw) + 1)
        present = (np.abs(x[sel] - q[2]) <= col(hw)) & (np.abs(y[:, sel] - q[3]) <= col(hh))
        return np.min(np.where(present, tick[sel], 999.0), axis=1)

    for j, q in enumerate(PORTALS[1:]):
        deadline = returning if j == 0 else np.full(n, 4.95 * T)
        w = portal * q.get(128, 1)
        h = reach * q.get(129, 1) + 15.0
        a = hit(y0, q, w, h)
        bad(a >= deadline - 0.002, f"P1 late portal {j + 1}")
        margins[f"portal {j + 1} spare ms"] = 1000 * (deadline - a)
        bad(hit(y1, q, w, h) < 900, f"P2 touches partner portal {j + 1}")
        wide = band(q, 25.0)
        margins[f"partner clearance at portal {j + 1}"] = np.min(np.abs(y1[:, wide] - q[3]), axis=1) - h
    for q in DECKS:
        w, h = extent(q)
        sel = band(q, w + 14)
        bad((np.abs(y0[:, sel] - q[3]) < h + 13.7).any(axis=1), "spider hits center platform")
        bad((np.abs(y1[:, sel] - q[3]) < h + 14.9).any(axis=1), "ball hits deck side")
    for j, q in enumerate(SENSORS):
        w, h = extent(q)
        opened = hit(y1, q, w + pad, h + pad)
        gate = next(o for o in THINGS if o[1] == 146 and str(q[51]) in str(o.get(57, 0)).split("."))
        w2, _h2 = extent(gate)
        spare = t_at(gate[2] - w2 - 15) - opened - q[10]
        margins[f"gate {j + 1} spare ms"] = spare * 1000
        bad(spare < 0, f"gate {j + 1} not fully open")
        bad(hit(y0, q, w + pad, h + pad) < 900, "wrong icon can trigger a latch")
    for q in HAZARDS:
        s = q.get(32, 1)
        gear = q[1] == 742
        radius = 13.5 * s if gear else 4 * s
        sel = band(q, radius + 16)
        dx = np.abs(x[sel] - q[2])
        for i, y in enumerate(paths):
            dy = np.abs(y[:, sel] - q[3])
            rbox = 15 if i == 1 or X.beat(q[2]) < 75 else 13.75
            if gear:
                d = np.hypot(np.maximum(0, dx - rbox), np.maximum(0, dy - rbox)) - radius
            else:
                d = np.maximum(dx - radius, dy - 8.5 * s) - rbox
            closest = d.min(axis=1)
            bad(closest < -0.01, f"P{i + 1} hazard {X.beat(q[2]):.3f}")
            if np.min(closest) < 35:
                margins[f"P{i + 1} hazard {X.beat(q[2]):.3f}"] = closest
        for at, lo, hi in [
            (returning, 13.75, 233),
            (meet, 13.75, 96.25),
            (leave, 13.75, 96.25),
            (meet2, 13.75, 131.25),
            (leave2, 13.75, 131.25),
        ]:
            if lo <= q[3] <= hi:
                bad(np.abs(x_at(at) - q[2]) < radius + 5, "obstructed spider path")
    if trace:
        for k, v in margins.items():
            print(k, "min", round(float(np.min(v)), 2), "median", round(float(np.median(v)), 2))
    return np.array(labels)[why]


def run(seed=1309, total=2048, spread=25, uncertain=False):
    rng = np.random.default_rng(seed)
    outcomes = Counter()
    for j in range(0, total, 256):
        n = min(256, total - j)
        dev = rng.uniform(-spread, spread, (n, len(BEATS)))
        hold = rng.uniform(39, 107, (n, len(BEATS)))
        a = audit(dev, hold, seed + j, uncertain)
        outcomes.update(a.tolist())
    print("±", spread, total, uncertain, outcomes, flush=True)
    return outcomes


def nominal():
    result = audit(np.zeros((1, len(BEATS))), DURATION[None, :] * 1000, 322, False, True)
    print(BEATS, DURATION, result)


if __name__ == "__main__":
    nominal()
    for i in (12, 20, 28, 38):
        run(total=1024, spread=i, uncertain=True)
