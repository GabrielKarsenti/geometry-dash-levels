"""Pick set-light accents from the measured spectrum of the cached song.

Work on an eighth-note grid so gates, player and set remain quantized together.
Classify local attack by spectral band. Quiet passages have no bass quota.
"""

from functools import lru_cache

import numpy as np

from canvas import OFFSET, T


@lru_cache(maxsize=1)
def measures():
    with np.load("study/energy844658.npz") as d:
        assert float(d["T"]) == T and OFFSET == 22.5
        t = d["t"]
        volume = d["bands"]
        times = OFFSET + np.arange(373) * T / 2 + d["phase"]
        flux = d["env"]
    scores = []
    for time in times:
        lo, mid, hi = np.searchsorted(t, [time - 0.085, time - 0.015, time + 0.085])
        q = volume[:, mid:hi]
        attack = np.maximum(0, q.max(axis=1) - np.median(volume[:, lo:mid], axis=1))
        bass, body, melody, treble = attack * 0.71 + q.mean(axis=1) * 0.29
        f = max(0, flux[mid:hi].max()) / 210
        scores.append((bass + 0.19 * body, treble + 0.14 * f, melody + 0.5 * body, f))
    return np.array(scores)


def pickups():
    # Keep one supporting bass accent per bar and give the high notes
    # one or two short answers. Quiet rooms breathe between entrances.
    a = measures()
    for n in range(0, 371, 8):
        bar = a[n : min(n + 8, 372)]
        calm = n < 32 or 160 <= n < 192 or n >= 320
        puzzle = 128 <= n < 146 or 288 <= n < 306
        bass = int(np.argmax(bar[:, 0]))
        if bar[bass, 0] > 0.36 and not puzzle:
            yield (n + bass) * 0.5, "jade", bar[bass, 0]
        if calm:
            r = int(np.argmax(bar[:, 2]))
            if bar[r, 2] > 0.15:
                yield (n + r) * 0.5, "ward", bar[r, 2]
        if puzzle:
            continue
        candidates = np.argsort(-bar[1::2, 1], kind="stable") * 2 + 1
        for k, j in enumerate(candidates[: 2 if 192 <= n < 320 else 1]):
            amp = bar[j, 1]
            if amp > 0.135:
                yield (n + int(j)) * 0.5, "cold" if k or n % 16 else "embers", amp


def arrange(p):
    p.accents = []
    for beat, band, amplitude in pickups():
        if band == "embers" or beat < 0.5 or beat >= 186.1:
            continue
        # The long lamp pulses ride the phrases, the much shorter ones
        # live only in the metal inlay and the submerged edge of the pier.
        if band == "ward" and beat % 4 == 0:
            continue
        strong = amplitude > 0.49
        duration = {"ward": 0.62, "jade": 0.63, "cold": 0.31, "embers": 0.35}[band]
        color = {
            "ward": "ffe1a0",
            "jade": "55d2be" if strong else "359a92",
            "cold": "fff7c5" if strong else "ccf8ed",
            "embers": "ffeab3" if strong else "ffbc72",
        }[band]
        p.pulse(beat, p.lights[band], color, duration, up=0.047)
        p.accents.append((beat, band, round(float(amplitude), 4)))
