"""Three living dangers placed within the old triangular silhouettes.

Everything fits in local space, including the stroke caps. The luminous
scallops and gilding face the player before the small internal details.
"""

from .flowerbed import _Frame

INK = "230d25"
OX = "75132d"
HEAT = "ec4131"
ORANGE = "ff7939"
LACQUER = "a31e2e"
GOLD = "ffb74e"
WARM = "fff1b1"


def crown(g, j, tip):
    """A tide pool lionfish fans out its three dorsal spines."""
    at = g.at
    # Fan base and opening between the spines.
    mouth = at(0, 0.027)
    pivot = at(0, 0.41)
    for k in (-1, 1):
        a = at(0.99 * k, 0.006)
        b = at(0.94 * k, 0.42)
        c = at(0.12 * k, 0.49)
        f = at(0.68 * k, 0.235)
        g.cut(a, b, mouth, OX, 1)
        g.cut(pivot, b, mouth, LACQUER, 2)
        g.cut(c, b, f, INK, 3)
        g.cut(a, at(k, 0.167), mouth, HEAT, 3)
        g.cut(f, b, at(0.22 * k, 0.066), HEAT if k == 1 else ORANGE, 4)
        # Forked pectoral and ivory chevrons. The top third is open water.
        d = at(0.978 * k, 0.538)
        g.cut(d, f, at(0.48 * k, 0.29), ORANGE, 5)
        g.seam(f, d, 1.06, GOLD, 6)
        g.seam(at(0.587 * k, 0.318), at(0.96 * k, 0.379), 1.12, WARM, 7, True)
        g.seam(at(0.46 * k, 0.196), at(0.74 * k, 0.23), 1.2, tip, 7, True)
        g.seam(a, at(0.086 * k, 0.072), 1.13, ORANGE, 6)
        g.cut(pivot, at(0.47 * k, 0.246), mouth, INK, 7)
        g.cut(pivot, at(0.42 * k, 0.275), at(0, 0.164), HEAT, 8)
        g.seam(at(0.38 * k, 0.272), at(0.106 * k, 0.232), 1.18, WARM, 9)
    # Long central dorsal with curving inner edge and crossed bars.
    crest = at(0, 0.994)
    heel = at(-0.19 if j % 2 else 0.19, 0.385)
    g.cut(crest, at(-0.72, 0.576), mouth, LACQUER, 4)
    g.cut(crest, at(0.702, 0.55), mouth, HEAT, 4)
    g.seam(at(-0.285, 0.365), crest, 1.27, GOLD, 6)
    g.cut(crest, at(0.676, 0.69), at(-0.54, 0.767), WARM, 8)
    g.seam(at(-0.465, 0.627), at(0.566, 0.661), 1.6, INK, 8)
    g.seam(at(-0.46, 0.502), at(0.451, 0.54), 1.53, tip, 9)
    g.seam(heel, at(0, 0.202), 0.65, LACQUER, 10, True)
    g.cut(at(0, 0.042), at(0.168, 0.161), at(-0.168, 0.161), ORANGE, 11)


def lotus(g, j, tip):
    """A fan of lacquer petals showing their mother-of-pearl lining."""
    at = g.at
    foot = at(0, 0.041)
    crown = at(0, 0.997)
    # Conch spine behind the petals, with a white gold streak.
    k = -1 if j % 2 else 1
    g.cut(crown, at(-0.68, 0.476), foot, LACQUER, 1)
    g.cut(crown, at(0.81, 0.402), foot, HEAT, 1)
    g.seam(at(0.39 * k, 0.418), crown, 1.36, ORANGE, 2)
    g.cut(crown, at(-0.67, 0.711), at(0.54, 0.831), WARM, 3)
    g.seam(at(-0.41, 0.675), at(0.56, 0.556), 1.07, tip, 4, True)
    for k in (-1, 1):
        leaf = at(0.982 * k, 0.576)
        # Each raised petal is two planes folded around an asymmetric vein.
        lobe = at(0.151 * k, 0.253)
        mid = at(0.78 * k, 0.274)
        g.cut(leaf, mid, foot, INK, 4)
        g.cut(leaf, lobe, foot, OX, 4)
        g.cut(leaf, mid, lobe, HEAT if k < 0 else LACQUER, 5)
        g.cut(leaf, at(0.72 * k, 0.363), lobe, ORANGE, 6)
        g.seam(leaf, lobe, 1.28, tip, 7)
        g.cut(leaf, at(0.93 * k, 0.46), at(0.82 * k, 0.457), WARM, 7, True)
        f = at(0.985 * k, 0.025)
        t = at(0.965 * k, 0.19)
        g.cut(t, foot, at(0.36 * k, 0.235), OX, 6)
        g.cut(t, f, foot, HEAT, 6)
        g.seam(t, at(0.256 * k, 0.101), 1.12, GOLD, 7)
        g.cut(at(0.843 * k, 0.127), f, at(0.66 * k, 0.063), tip, 8, True)
        g.seam(foot, f, 1.35, OX, 8)
        # Final central petal. Dark around the luminous pearl teardrop.
        v = at(0.346 * k, 0.233)
        g.cut(at(0, 0.513), foot, v, INK, 8)
        g.seam(at(0, 0.513), v, 1.14, ORANGE, 9)
        g.seam(foot, v, 1.24, GOLD, 9)
        g.cut(at(0, 0.367), at(0.14 * k, 0.217), at(0, 0.152), WARM if k < 0 else GOLD, 10)


def koi(g, j, tip):
    """A leaping scarlet carp, with a hooked tail and a gold-rimmed eye."""
    k = -1 if j % 3 == 1 else 1

    def a(x, y):
        return g.at(k * x, y)

    jaw = a(-0.06, 0.99)
    arch = a(0.777, 0.56)
    chin = a(-0.826, 0.62)
    flank = a(-0.585, 0.33)
    belly = a(0.268, 0.205)
    tail = a(0.445, 0.158)
    g.cut(jaw, chin, arch, HEAT, 2)
    g.cut(chin, arch, flank, ORANGE, 2)
    g.cut(flank, arch, belly, HEAT, 2)
    g.cut(arch, belly, tail, OX, 2)
    g.cut(tail, flank, belly, LACQUER, 2)
    g.cut(jaw, arch, a(0.192, 0.44), OX, 3)
    g.cut(flank, belly, a(0.191, 0.464), LACQUER, 3)
    g.cut(belly, tail, a(0.976, 0.27), HEAT, 3)
    g.cut(belly, a(0.976, 0.27), a(0.678, 0.04), LACQUER, 4)
    g.cut(a(0.678, 0.04), belly, a(-0.859, 0.028), HEAT, 4)
    g.cut(belly, a(-0.859, 0.028), a(-0.56, 0.116), ORANGE, 5)
    g.cut(chin, a(-0.918, 0.266), flank, OX, 5)
    g.seam(chin, a(-0.918, 0.266), 1.31, GOLD, 6)
    g.seam(belly, a(0.976, 0.27), 1.21, ORANGE, 6)
    g.seam(a(-0.859, 0.028), a(0.576, 0.068), 1.19, GOLD, 6)
    g.seam(arch, a(0.755, 0.324), 1.54, HEAT, 6)
    g.seam(chin, jaw, 1.32, tip, 6)
    g.cut(jaw, a(-0.606, 0.762), a(0.503, 0.781), WARM, 7)
    g.cut(a(-0.646, 0.592), a(0.575, 0.572), a(-0.282, 0.49), INK, 7)
    g.seam(a(-0.634, 0.558), a(0.332, 0.432), 1.07, tip, 8)
    g.cut(a(0.18, 0.426), a(0.951, 0.461), belly, ORANGE, 8)
    g.seam(a(0.27, 0.42), a(0.95, 0.45), 1.01, WARM, 9, True)
    # The red and ivory scale pattern is repeated on the dorsal fin.
    for n in range(3):
        y = 0.403 - 0.074 * n
        x = -0.489 + n * 0.197
        g.seam(a(x, y + 0.019), a(x + 0.25, y - 0.048), 1.03, WARM if n != 1 else GOLD, 8, True)
    g.seam(a(-0.431, 0.664), a(0.167, 0.707), 3.14, INK, 8)
    g.seam(a(-0.272, 0.679), a(0.081, 0.701), 1.56, WARM, 9)
    g.seam(a(-0.135, 0.675), a(-0.057, 0.69), 0.79, INK, 10, True)


def carve(s, w, h, kind, j, tip):
    {"lotus": lotus, "lionfish": crown, "koi": koi}[kind](_Frame(s, w, h), j, tip)
