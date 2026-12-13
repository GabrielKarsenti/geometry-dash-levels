"""Light selected focal details on musical attacks independent of the transport clock."""

import itertools
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

from canvas import OFFSET, T, mix
from route import SCENES


def picked():
    data = np.load(Path("study") / "energy844658.npz")
    assert float(data["T"]) == T
    times = data["t"]
    b = (times - OFFSET) / T
    _subs, bass, tonal, treble = data["bands"]
    # An attack in the winds should still be audible to the lamps in the quiet 16 beats,
    # even when the surrounding percussion would dominate a song-wide threshold.
    harmonic = gaussian_filter1d(0.71 * tonal + 0.19 * bass + 0.10 * treble, 1.77)
    contrast = np.maximum(0, harmonic - np.roll(harmonic, 13))
    attack = 0.3 * contrast + 0.7 * np.maximum(0, np.gradient(harmonic)) * 9
    bounds = [a for a, _ in SCENES] + [168]
    for lo, hi in itertools.pairwise(bounds):
        local = attack[(b >= lo) & (b < hi)]
        unit = np.percentile(local, 97)
        peaks = find_peaks(attack, distance=51)[0]
        hits = [int(t) for t in peaks if lo + 0.13 < b[t] < hi - 0.16]
        best = []
        for a in range(lo, hi, 4):
            choices = sorted([i for i in hits if a <= b[i] < a + 4], key=lambda t: -attack[t])
            # Don't keep an accent under every downbeat if a syncopation carries the phrase.
            n = 0
            for t in choices:
                if all(abs(b[t] - b[p]) > 0.794 for p in best):
                    best.append(t)
                    n += 1
                    if n == 2:
                        break
        for t in sorted(best):
            tone = min(1.0, max(0.25, float(attack[t] / unit) * 0.63))
            yield round(float(b[t]), 4), round(tone, 3)


def attach(p):
    p.aria = p.color("050410", 0.47, True, key="instrument accents")
    p.solo = list(picked())
    for b, accent in p.solo:
        dest = "96fff0" if 52 < b < 96 or 112 < b < 140 else "ffb682" if 96 < b < 112 else "ffe390"
        color = mix("532b64" if b < 52 or b >= 144 else "115377", dest, accent)
        p.pulse(b - 0.043, p.aria, color, n=0.42 + accent * 0.15, up=0.043, hold=0.053)


if __name__ == "__main__":
    notes = list(picked())
    print(len(notes), [b for b, c in notes if b < 16 or 80 < b < 96])
