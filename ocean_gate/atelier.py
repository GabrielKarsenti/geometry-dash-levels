"""Build the decorated branch directly on the locked local Oceangate layout."""

import itertools
import json
from functools import lru_cache
from math import cos, radians, sin
from pathlib import Path
from xml.etree import ElementTree as ET

import shapely

import canvas
from canvas import Canvas, row
from layout import make
from layout_checkfile import decode
from layout_groups import compact, tags
from layout_motion import Motion
from layout_safe import strip_desc
from layout_sweep import Sweep
from render_plan import PORTALS
from safe import flat, sha, unpack
from score_cuts import END
from vectors import (
    gem,
)
from vectors import (
    path as draw_path,
)
from vectors import (
    poly as draw_polygon,
)

TITLE = "Ocean gate"
SOURCE = "OG17b"
APPROVED = "1c4d3414daa3a36c4f015b0c91f6c0a28d3a71cd5e0ba71ad3eee93252113021"
FOLDER = Path(__file__).resolve().parent
OUT = FOLDER.parents[5] / "outputs" / TITLE / "Brushwork"
COLLISION = (207, 216, 1707)
SCENES = (
    (0, "The missing sun"),
    (16, "Lantern causeway"),
    (28, "Twin currents"),
    (40, "The dive"),
    (48, "Riptide"),
    (64, "The first seal"),
    (80, "The stolen sunset"),
    (96, "The masked guardian"),
    (112, "Furnace shrine"),
    (128, "Pearl diver"),
    (144, "The second seal"),
    (160, "The return"),
    (176, "Through the horizon"),
    (188.5, "The sea takes wing"),
    (200, "A light comes home"),
)
SEA = "08162a"
DARK = "040d1d"
LIP = "99fce9"
COPPER = "bc7644"
GOLD = "ffb453"
SUN = "ffdc84"
ICE = "cbfff2"
TIDE = "31cfc6"
HOT = "ff623c"
ROSE = "ffa374"


def contents(path):
    entry = flat(ET.fromstring(path.read_bytes()))
    raw = unpack(entry["k4"].encode())
    hdr, *lines, end = raw.split(";")
    assert not end and len(lines) == int(entry["k48"])
    return entry, sha(raw.encode()), hdr, lines


@lru_cache(maxsize=1)
def original():
    value = contents(Path(f"build/{SOURCE}.gmd"))
    assert value[0]["k2"] == "Oceangate" and value[1] == APPROVED
    return value


@lru_cache(maxsize=1)
def simulation():
    from .drift import MASK, diagnostic

    p, r = diagnostic(FOLDER.parent.name)
    m = Motion(p, r).run()
    sw = Sweep(m)
    assert not m.bad and not sw.impacts and len(sw.open) == 3
    byindex = {id(o): i for i, o in enumerate(p.ob)}
    events = {p.slots[byindex[id(o)]]: t for t, o in sw.open.values()}
    events.update({i: m.fired[b][0] for i, b in MASK.items()})
    return m, sw, events


def polished_point(seq, n=2):
    points = list(seq)
    for _ in range(n):
        points = [
            points[0],
            *(
                (x + u * (x2 - x), y + u * (y2 - y))
                for (x, y), (x2, y2) in itertools.pairwise(points)
                for u in (0.25, 0.75)
            ),
            points[-1],
        ]
    return points


def blade(p, x, y, w, h, col, z=0, a=0, **kwargs):
    return p.shape(3628, x, y, w, h, col, z, a, **kwargs)


def ring(p, x, y, d, c, z=0, **kw):
    return p.shape(3622, x, y, d, d, c, z, **kw)


def lens(p, x, y, w, h, c, z=0, a=0, **kw):
    return p.shape(3622, x, y, w, h, c, z, a, **kw)


def mist(p, x, y, w, h, c, z=0, a=0, **kw):
    return p.shape(1011, x, y, w, h, c, z, a, **kw)


def sparkle(p, x, y, h, c, z=0, **kw):
    gem(p, x, y, h * 0.14, h, c, z, **kw)
    gem(p, x, y, h * 0.63, h * 0.1, c, z, **kw)


def streak(p, x, y, u, v, w, c, z=0, **kw):
    from math import atan2, degrees, hypot

    a = degrees(atan2(v - y, u - x))
    return p.shape(3624, (x + u) / 2, (y + v) / 2, hypot(v - y, u - x), w, c, z, a, **kw)


def poly(p, pts, color, z=0, **kw):
    """Drop subpixel corners before triangulating. Preserve silhouette topology."""
    if len(pts) > 5:
        geom = shapely.Polygon(pts)
        if geom.is_valid and not geom.is_empty:
            tol = (
                0.67
                if p.layer in (12, 13, 14, 15, 16, 17, 18, 19, 24, 25, 26, 29)
                else 0.52
                if p.layer in (21, 22, 23)
                else 0.28
            )
            reduced = geom.simplify(tol / abs(p.s), preserve_topology=True)
            if not reduced.is_empty:
                pts = list(reduced.exterior.coords)[:-1]
    if p.layer in {
        12,
        13,
        14,
        15,
        16,
        17,
        18,
        19,
        21,
        22,
        23,
        24,
        25,
        26,
        28,
        30,
        31,
        32,
        38,
        40,
        42,
        46,
        48,
    }:
        from .paper import trimmed

        trimmed(p, pts, color, z, **kw)
    else:
        draw_polygon(p, pts, color, z, **kw)


def path(p, pts, w, c, z=0, **kw):
    if len(pts) > 4 and not kw.get("closed"):
        quality = 0.39 if p.layer < 30 else 0.23
        tol = min(quality / abs(p.s), abs(w) * 0.52)
        pts = list(shapely.LineString(pts).simplify(tol).coords)
    draw_path(p, pts, w, c, z, **kw)


def taper(p, pts, widths, c, z=0, **kw):
    """Integral tapered ribbon with a clean normal at each knot."""
    from math import hypot

    if len(widths) == 2 and len(pts) > 2:
        lo, hi = widths
        widths = [lo + (hi - lo) * i / (len(pts) - 1) for i in range(len(pts))]
    assert len(widths) == len(pts)
    # Tiny flexing highlights read as strokes at normal game scale.
    # Joining them with a strip avoids triangulating a very thin polygon.
    if p.layer in (
        12,
        13,
        14,
        15,
        16,
        17,
        18,
        19,
        21,
        22,
        23,
        24,
        25,
        26,
        28,
        30,
        38,
        40,
        42,
        46,
        48,
    ) and max(widths) * p.s < (3.42 if kw.get("hd") else 2.36):
        for j, ((a, b), (x, y)) in enumerate(itertools.pairwise(pts)):
            w = (widths[j] + widths[j + 1]) * 0.5
            if w * p.s < 0.15:
                continue
            if j == 0 and widths[j] < 0.26 * w or j == len(pts) - 2 and widths[j + 1] < 0.26 * w:
                streak(
                    p,
                    a - 0.31 * (x - a),
                    b - 0.31 * (y - b),
                    x + 0.31 * (x - a),
                    y + 0.31 * (y - b),
                    w * 1.4,
                    c,
                    z,
                    **kw,
                )
            else:
                p.line(a, b, x, y, w, c, z, **kw)
        return
    top = []
    bottom = []
    for i, ((x, y), w) in enumerate(zip(pts, widths)):
        u, v = pts[max(i - 1, 0)]
        dx, dy = pts[min(i + 1, len(pts) - 1)]
        dx -= u
        dy -= v
        h = w * 0.5 / max(0.01, hypot(dx, dy))
        top.append((x - dy * h, y + dx * h))
        bottom.append((x + dy * h, y - dx * h))
    poly(p, top + bottom[::-1], c, z, **kw)


def pivot(p, x=0, y=0):
    g = p.group()
    p.dot(x, y, 1, ("ffffff", 0), -1, g=g, hd=False)
    return g


def center(v, a):
    return v * cos(radians(a)), v * sin(radians(a))


def shape_size(o):
    return (30 * o.get(32, 1) * o.get(128, 1), 30 * o.get(32, 1) * o.get(129, 1))


class Stage(Canvas):
    def __init__(self):
        base, r = make()
        from .drift import rebuild

        _, _, _, source = original()
        assert [row(o) for o in compact(base).ob] == source
        rebuild(base, r)
        packed = compact(base)
        self.__dict__.update(packed.__dict__)
        self.route = r
        encoded = [row(o) for o in self.ob]
        # Match precision and property order to the actual accepted export.
        self.ob = [decode(s) for s in encoded]
        self.start_rows = len(self.ob)
        self.skin_bindings = {}
        self.orb_bindings = {}
        # Source ordinals are only for matching artwork. Retired slots never
        # enter the export, physically or visually.
        self.builtins = [{1: 0, 2: 0, 3: 0} for _ in range(max(self.slots) + 1)]
        for slot, o in zip(self.slots, self.ob, strict=True):
            self.builtins[slot] = o
        self.original_groups = self.ng
        self.segments = {}
        self.shape_id.update({1011: 30, 1830: 15, 1835: 30, 1837: 30, 3629: 30})
        hide = self.group("ink | concealed hit silhouettes")
        self.conceal = hide
        self.veil = self.group("ink | suppressed portal art")
        self.alpha(0.002, self.veil, 0)
        self.alpha(0.002, hide, 0)
        for o in self.builtins:
            if o[1] in COLLISION or o[1] in PORTALS:
                g = self.veil if o[1] in PORTALS else hide
                if g == self.veil:
                    assert 96 not in o and 135 not in o
                    o[96] = 1
                o[135] = 1
                o[57] = ".".join(map(str, (*tags(o), g)))
        self.lights = {}
        self.initial.update({1000: "061420", 1001: "050e1b", 1009: "071324"})
        self.end_x = max(o[2] for o in self.builtins)
        self._colors = {}
        self.panoramic_rows = set()
        self.palette_ready = False

    def color(self, c, alpha=1, blend=False, key=None):
        if isinstance(c, int):
            return c
        if isinstance(c, tuple):
            return self.color(*c)
        if key is not None:
            return super().color(c, alpha, blend, key)
        rgb = c.lower().lstrip("#")
        if blend and 0 < alpha < 1:
            from .daylight import luminous

            if self.layer == 11:
                alpha *= 0.56
            elif self.layer == 22 and self.z < -300:
                alpha *= 0.67
            elif self.layer in (12, 13, 14, 16, 17, 19):
                alpha *= 0.82
            rgb, alpha = luminous(rgb, alpha), 1
        k = (rgb, round(alpha, 3), int(blend), None)
        if k in self.ch:
            return self.ch[k]
        if k not in self._colors:
            from .pigments import FIRST_SWATCH

            assert not self.palette_ready
            self._colors[k] = FIRST_SWATCH + len(self._colors)
        return self._colors[k]

    def locked(self, name, c, a=1, blend=False):
        if name not in self.lights:
            self.lights[name] = self.color(c, a, blend, key=name)
        return self.lights[name]

    def section(self, func):
        n = len(self.ob)
        func(self)
        self.segments[func.__name__] = len(self.ob) - n

    def companions(self, o):
        return [g for g in tags(o) if g not in (self.veil, self.conceal)]

    def settle(self):
        from .daylight import lift
        from .pigments import proof

        proof(self)
        lift(self)
        # Do not spend LDM draw calls on fine metallic inlays or brush
        # nicks. Physical silhouettes, native icons and cue glyphs are exempt.
        axes = {o[71] for o in self.ob if 71 in o}
        for o in self.ob[self.start_rows :]:
            # Some hinges are deliberately tiny invisible dots. Their transform
            # is essential in both versions even when fine glints are disabled.
            if not axes.isdisjoint(tags(o)):
                continue
            if o[1] in (211, 3621, 3624, 693, 3628, 1830) and not o.get(103):
                layer = o.get(20)
                if layer in (9, 33, 34, 35, 36, 37) or 21 not in o:
                    continue
                if min(o.get(128, 1), o.get(129, 1)) < 0.021 and layer < 30:
                    o[103] = 1
        # Enforce two distinct bounds. Only the final cut can extend the run.
        assert max(q[2] for q in self.ob[: self.cut_index]) == self.end_x
        assert max(q[2] for q in self.ob) == self.finish_x
        assert self.ng < 10000 and len(self.ch) < 999
        for o in self.ob:
            assert len(tags(o)) <= 10
        # Purely ornamental groups may be absent on a slower device. Never
        # retire a trigger from the accepted score.
        used = {g for o in self.ob if not o.get(103) for g in tags(o)}
        for o in self.ob[self.start_rows :]:
            if o[1] in (901, 1007, 1346, 2067) and o[51] not in used:
                o[103] = 1
        return self

    def publish(self, label):
        import re

        assert re.fullmatch(r"Sunset[A-Za-z0-9_-]+", label)
        path = Path(f"build/{label}.gmd")
        if path.exists():
            raise FileExistsError(path)
        before = canvas.TITLE, canvas.DESC
        try:
            canvas.TITLE, canvas.DESC = TITLE, ""
            self.export(label, beats=END)
        finally:
            canvas.TITLE, canvas.DESC = before
        path.write_bytes(strip_desc(path.read_bytes()))
        (FOLDER / f"{label}-parts.json").write_text(json.dumps(self.segments, indent=2))
        return path


def create():
    from . import (
        ascent,
        banks,
        bay,
        breakers,
        chime,
        curtains,
        exposure,
        finale,
        fittings,
        fracture,
        koi,
        littoral,
        locks,
        manta,
        openwater,
        palace,
        palette,
        pearl,
        porcelain,
        release,
        river,
        sanctuary,
        seals,
        shrine,
        soaring,
        waterglass,
    )

    p = Stage()
    from . import rafts

    p.section(palette.light)
    p.section(rafts.sun)
    p.section(exposure.waterlight)
    p.section(porcelain.beaches)
    p.section(bay.overture)
    p.section(bay.reprise)
    p.section(banks.scroll)
    p.section(banks.procession)
    p.section(river.lantern_ferry)
    p.section(koi.twin)
    p.section(banks.dive)
    p.section(chime.bronze_toll)
    p.section(breakers.surge)
    p.section(breakers.bloom)
    p.section(seals.locks)
    p.section(sanctuary.courtyard)
    p.section(fracture.glass)
    p.section(fracture.twinflow)
    p.section(ascent.sea_spirit)
    p.section(palace.furnace)
    p.section(pearl.whales)
    from .oath import begin

    begin(p)
    p.section(release.returning)
    from . import aftersun, pelagic

    p.section(aftersun.goldbreak)
    p.section(pelagic.currents)
    p.section(openwater.veil)
    p.section(openwater.rays)
    p.section(waterglass.blueglass)
    p.section(waterglass.pollen)
    p.section(openwater.inlet)
    p.section(shrine.torii)
    p.section(shrine.sunset)
    p.section(manta.passage)
    p.section(curtains.wings)
    p.section(littoral.shelf)
    p.section(soaring.flight)
    p.section(finale.crossing)
    p.section(locks.wire)
    p.section(locks.receivers)
    from .inkshore import settings, shelves

    p.section(settings)
    p.section(shelves)
    p.section(fittings.traffic)
    p.section(fittings.cast)
    from .schools import animate

    p.section(animate)
    from .guardian import challenge
    from .homecoming import homecoming
    from .refraction import waves
    from .undertow import undertow

    p.section(challenge)
    p.section(undertow)
    p.section(waves)
    p.cut_index = len(p.ob)
    p.section(homecoming)
    return p.settle()
