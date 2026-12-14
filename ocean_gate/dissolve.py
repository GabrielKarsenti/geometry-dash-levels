"""Musical handoffs between paintings. The foreground owns the accents.

Each row gives the first brush, the start and end of the still reading,
the last brush, and the drift in world units per beat. Four beats make
one bar. A wake carries across each handoff while the next actor enters.
"""

import itertools
from dataclasses import dataclass

from canvas import T
from layout import X


@dataclass(frozen=True)
class Exposure:
    first: float
    full: float
    leaving: float
    last: float
    drift: float
    strength: float = 1.0

    def __post_init__(self):
        assert 0 <= self.first < self.full < self.leaving < self.last < 189
        assert 0.0 < self.strength <= 1


# Leave the climax and the folding doors on their precise keyframes.
# Extend their approach instead. Keep the bay moored for the final cut.
REELS = {
    "inlet | dive": Exposure(4.25, 10, 13.2, 19.9, 9.1),
    "causeway | lintels": Exposure(10.75, 16, 24.4, 32.6, 6.2),
    "causeway | lights": Exposure(11.8, 16.4, 24.3, 30.82, 14, 0.88),
    "ferry | river light": Exposure(10.8, 16, 25.25, 32, 4.8),
    "ferry | river smoke": Exposure(11.41, 17.55, 24.31, 30.3, 8.3, 0.77),
    "ferry | homeward": Exposure(11.7, 16.25, 25.7, 31.7, -20.1),
    "twin | eddies": Exposure(23.42, 30, 37.15, 45.15, 10.1, 0.71),
    "twin | two carp": Exposure(24.62, 30.73, 37.33, 44.2, 6.3),
    "dive | cliffs": Exposure(35.5, 42.1, 48.5, 55, 7.65),
    "dive | first sight": Exposure(36.54, 42.5, 45.1, 50.3, -33, 0.83),
    "dive | bell": Exposure(40.71, 45.64, 48.87, 53.42, 17.24),
    # The crest rolls through the same column as the pulsing bells. The
    # leading jelly rises behind the foam. Its trailing arms inherit the foam's arc.
    "surf | downstream": Exposure(42, 49.81, 60.21, 67.5, 8.61, 0.68),
    "surf | flood crest": Exposure(44.62, 48.49, 52.81, 60.04, 17.51),
    "surf | spray": Exposure(45, 48.43, 56.16, 63.01, 15.13, 0.83),
    "jellies | first bloom": Exposure(51.14, 58.17, 62.18, 68.24, 10.7),
    "undertide | chamber": Exposure(60.1, 66.11, 73.58, 79.76, 3.85),
    "undertide | ebb": Exposure(69.5, 74, 78.3, 84.2, 11.53, 0.78),
    "breach | cut crystal": Exposure(96.35, 98.17, 99.37, 104.36, 25, 0.66),
    "breach | caustics": Exposure(96.1, 98.84, 102, 108.31, 7.44, 0.82),
    "breach | current lines": Exposure(96.15, 101.51, 104.1, 109.6, 16.04, 0.6),
    "tide | dragon": Exposure(109.66, 113.31, 117.84, 123.85, -19.5, 0.84),
    "crossing | two currents": Exposure(100.84, 104.34, 109.56, 115.27, 24.7, 0.51),
    "palace | gold roof": Exposure(111.66, 117.68, 121.7, 130.11, 8.35),
    "palace | embers": Exposure(109.75, 116.57, 122.87, 131.6, 13.7, 0.79),
    "palace | undertow": Exposure(116.27, 121.04, 124.12, 132.35, 17.61, 0.88),
    "pearl | seabed": Exposure(121.8, 129.64, 139.38, 146.55, 7.35),
    "pearl | cetaceans": Exposure(123.16, 130.52, 139.54, 146.48, 16.24),
    "pearl | flotsam": Exposure(125.48, 132.78, 137.27, 144.2, 16.61, 0.69),
    "daybreak | chamber": Exposure(140.09, 146.51, 153.9, 160.64, 3.85),
    "daybreak | ebb": Exposure(149.64, 154, 157.67, 164.42, 11.4, 0.78),
    "return | light wells": Exposure(153.64, 161.08, 168.24, 177.5, 8.72),
    "return | last swim": Exposure(155.2, 161.73, 170.53, 176.42, -29.64),
    "return | festival": Exposure(153.44, 161.85, 170.16, 178.09, 11.5, 0.91),
    "bay | crane": Exposure(171.82, 176.18, 180.77, 184.69, -39.84),
}


def ramp(p, group, at, to, a, b):
    """A soft approach and release with complementary 3-segment fades."""
    d = to - at
    assert d > 0.15
    for t, h, f in ((0, 0.24, 0.118), (0.24, 0.52, 0.882), (0.76, 0.24, 1)):
        p.alpha(at + d * t, group, a + (b - a) * f, d * h - 0.008)


def fade_reel(p, name, group, reel):
    r = reel
    p.reels = getattr(p, "reels", {})
    p.reels[name] = (group, r)
    # The first cliff is within the opening camera's left third even
    # before it starts drifting. Suppress it on the first simulation tick.
    p.alpha(0.002 if name == "inlet | dive" else r.first - 3, group, 0)
    ramp(p, group, r.first, r.full, 0, r.strength)
    ramp(p, group, r.leaving, r.last, r.strength, 0)


# Keep each major subject established while its successor arrives. Check
# the decoded group envelopes, including rounding to GD trigger precision.
HANDOFFS = (
    ("ferry | homeward", "twin | two carp"),
    ("twin | two carp", "dive | cliffs"),
    ("dive | bell", "surf | flood crest"),
    ("surf | flood crest", "jellies | first bloom"),
    ("jellies | first bloom", "undertide | chamber"),
    ("tide | dragon", "palace | gold roof"),
    ("palace | gold roof", "palace | undertow"),
    ("palace | undertow", "pearl | cetaceans"),
    ("pearl | cetaceans", "daybreak | chamber"),
    ("daybreak | chamber", "return | light wells"),
    ("return | last swim", "bay | crane"),
)


def inspect(p):
    assert set(p.reels) == set(REELS)
    timeline = {}
    for name, (group, r) in p.reels.items():
        cmds = sorted((q for q in p.ob if q[1] == 1007 and q[51] == group), key=lambda q: q[2])
        assert len(cmds) == 7 and not cmds[0][35] and not cmds[-1][35]
        nodes = [(X.beat(q[2]), q[10] / T, q[35]) for q in cmds]
        assert all(a + t <= b + 0.004 for (a, t, _), (b, _, _) in itertools.pairwise(nodes))
        assert abs(nodes[1][0] - r.first) < 0.002
        assert abs(sum(nodes[3][:2]) - r.full) < 0.011
        assert abs(nodes[4][0] - r.leaving) < 0.002
        assert abs(sum(nodes[-1][:2]) - r.last) < 0.011
        assert abs(nodes[3][2] - r.strength) < 0.002
        timeline[name] = nodes

    def opacity(name, b):
        a = 0
        for t, n, end in timeline[name]:
            if t > b:
                break
            if n and b < t + n:
                return a + (end - a) * (b - t) / n
            a = end
        return a

    report = []
    for outgoing, incoming in HANDOFFS:
        a = max(REELS[incoming].first, REELS[outgoing].full)
        b = min(REELS[outgoing].last, REELS[incoming].leaving)
        assert b - a >= 4, (outgoing, incoming)
        combined = [
            (opacity(outgoing, a + (b - a) * j / 120), opacity(incoming, a + (b - a) * j / 120))
            for j in range(121)
        ]
        assert min(sum(pair) for pair in combined) > 0.57, (
            outgoing,
            incoming,
            min(sum(pair) for pair in combined),
        )
        report.append(
            {
                "outgoing": outgoing,
                "incoming": incoming,
                "overlap_sec": round((b - a) * T, 3),
                "both_visible_samples": sum(min(pair) > 0.12 for pair in combined),
                "minimum_combined_opacity": round(min(sum(pair) for pair in combined), 3),
            }
        )
    return {"plates": len(timeline), "staged_crossfades": report}
