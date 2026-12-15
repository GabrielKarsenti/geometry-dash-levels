"""Small serializer for original GD geometry and trigger choreography, all distances in editor units."""

import base64
import gzip
import hashlib
import json
import math
from contextlib import contextmanager
from pathlib import Path

T = 60 / 128
OFFSET = 22.5
SPEED = [311.58, 251.16, 387.42, 468, 576]
SONG = 844658
TITLE = "Tideglass"
DESC = "A sleeping clock beneath the sea. Wake it before the tide turns. Music by Creo."


def rgb(s):
    return tuple(bytes.fromhex(s.lstrip("#")))


def mix(a, b, t):
    return bytes(max(0, min(255, round(c * (1 - t) + d * t))) for c, d in zip(rgb(a), rgb(b))).hex()


def num(v):
    if isinstance(v, float):
        assert math.isfinite(v)
        return f"{v:.5f}".rstrip("0").rstrip(".") if round(v, 5) != 0 else "0"
    if isinstance(v, bool):
        return str(int(v))
    return str(v)


def encode(v):
    return base64.urlsafe_b64encode(v).decode()


def row(d):
    return ",".join(num(n) for p in d.items() for n in p)


class Canvas:
    def __init__(self, xmap=None, speed=0):
        self.x = xmap or (lambda b: SPEED[speed] * T * b)
        self.speed = speed
        self.ob = []
        self.ch = {}
        self.initial = {1000: "0a1929", 1001: "0c2032", 1009: "091b2b", 1002: "fff2d3", 1004: "ffffff"}
        self.grp = []
        self.ng = 0
        self.labels = {}
        self.layer = 1
        self.high = False
        self.z = 0
        self.ox = self.oy = 0
        self.s = 1
        self.events = []
        self.shape_id = {
            211: 30,
            693: 30,
            3621: 30,
            3622: 30,
            3624: 30,
            3625: 30,
            3628: 30,
            3636: 60,
            3637: 60,
            1764: 8,
            1888: 60,
            1886: 30,
        }

    def group(self, tag=None):
        self.ng += 1
        if tag:
            assert tag not in self.labels
            self.labels[tag] = self.ng
        return self.ng

    @contextmanager
    def place(self, x=0, y=0, s=1, z=0, g=None, hd=None, layer=None):
        vals = (self.ox, self.oy, self.s, self.z, self.grp, self.high, self.layer)
        self.ox += x * self.s
        self.oy += y * self.s
        self.s *= s
        self.z += z
        if g:
            self.grp = self.grp + ([g] if isinstance(g, int) else list(g))
        if hd is not None:
            self.high = hd
        if layer is not None:
            self.layer = layer
        try:
            yield self
        finally:
            self.ox, self.oy, self.s, self.z, self.grp, self.high, self.layer = vals

    def color(self, c, alpha=1, blend=False, key=None):
        if isinstance(c, int):
            return c
        if isinstance(c, tuple):
            return self.color(*c)
        info = (c.lstrip("#").lower(), round(alpha, 3), int(blend), key)
        if info not in self.ch:
            self.ch[info] = len(self.ch) + 1
        assert len(self.ch) < 999
        return self.ch[info]

    def obj(self, i, x, y, d=None):
        o = {1: i, 2: round(x, 3), 3: round(y, 3), **(d or {})}
        self.ob.append(o)
        return o

    def shape(self, i, x, y, w, h, c, z=0, a=0, *, g=None, hd=None, base=None, more=None):
        w, h = w * self.s, h * self.s
        if min(abs(w), abs(h)) < 0.09:
            return
        z = round(self.z + z)
        layer = 1 + 2 * ((z + 100) // 200)
        assert -5 <= layer <= 9, z
        q = base or self.shape_id[i]
        if isinstance(q, tuple):
            u, v = q
        else:
            u = v = q
        sx = abs(w) / u
        sy = abs(h) / v
        d = {
            21: self.color(c),
            24: layer,
            25: (z + 100) % 200 - 100,
            20: self.layer,
            64: 1,
            67: 1,
            96: 1,
            121: 1,
            128: sx,
            129: sy,
        }
        if w < 0:
            d[4] = 1
        if h < 0:
            d[5] = 1
        if a:
            d[6] = -a
        gs = self.grp + ([g] if isinstance(g, int) else list(g or ()))
        if gs:
            d[57] = ".".join(map(str, dict.fromkeys(gs)))
        if self.high if hd is None else hd:
            d[103] = 1
        if more:
            d.update(more)
        return self.obj(i, self.ox + x * self.s, self.oy + y * self.s, d)

    def rect(self, x, y, w, h, c, z=0, a=0, **kw):
        return self.shape(211, x, y, w, h, c, z, a, **kw)

    def line(self, x, y, X, Y, r, c, z=0, **kw):
        return self.rect(
            (x + X) * 0.5,
            (y + Y) * 0.5,
            math.hypot(X - x, Y - y) + 0.12,
            r,
            c,
            z,
            math.degrees(math.atan2(Y - y, X - x)),
            **kw,
        )

    def dot(self, x, y, d, c, z=0, **kw):
        return self.shape(3621, x, y, d, d, c, z, **kw)

    def oval(self, x, y, w, h, c, z=0, a=0, **kw):
        return self.shape(3621, x, y, w, h, c, z, a, **kw)

    def glow(self, x, y, w, h, c, z=0, alpha=0.4, a=0, **kw):
        return self.shape(1888, x, y, w, h, self.color(c, alpha, True), z, a, **kw)

    def trigger(self, b, i, d, slot=0):
        o = self.obj(i, max(1, self.x(b)), 510 + slot * 35, {20: 80, 36: 1, **d})
        self.events.append((b, i, d))
        return o

    def move(self, b, g, dx, dy, n, *, ease=0, lock=False):
        self.trigger(b, 901, {51: g, 28: dx, 29: dy, 10: n * T, 30: ease, 85: 2, 58: int(lock)}, 1)

    def rotate(self, b, g, center, deg, n, ease=0):
        turns = math.trunc(deg / 360)
        self.trigger(
            b,
            1346,
            {
                51: g,
                71: center,
                68: deg - 360 * turns,
                **({69: turns} if turns else {}),
                10: n * T,
                30: ease,
                85: 2,
            },
            2,
        )

    def scale(self, b, g, center, f, n, ease=0):
        self.trigger(b, 2067, {51: g, 71: center, 150: f, 151: f, 10: n * T, 30: ease, 85: 2}, 3)

    def alpha(self, b, g, amount, n=0):
        self.trigger(b, 1007, {51: g, 35: amount, 10: n * T}, 4)

    def zoom(self, b, v, n=0):
        self.trigger(b, 1913, {371: v, 10: n * T, 30: 1, 85: 2}, 5)

    def pulse(self, b, channel, col, n=0.7, up=0.02, hold=0):
        r, g, h = rgb(col)
        self.trigger(
            b,
            1006,
            {51: self.color(channel), 7: r, 8: g, 9: h, 45: up * T, 46: hold * T, 47: n * T, 52: 0},
            6,
        )

    def tint(self, b, channel, col, n=0, op=1, blend=False):
        r, g, h = rgb(col)
        self.trigger(
            b, 899, {23: self.color(channel), 7: r, 8: g, 9: h, 10: n * T, 35: op, 17: int(blend)}, 7
        )

    def start(self, x=0.01, y=15, mode=0, speed=None, flip=False):
        self.obj(
            31,
            x,
            y,
            {
                36: 1,
                20: 82,
                "kA2": mode,
                "kA3": 0,
                "kA8": 0,
                "kA4": self.speed if speed is None else speed,
                "kA9": 1,
                "kA10": 0,
                "kA11": int(flip),
            },
        )

    def wall(self, x):
        for y in range(15, 481, 30):
            self.obj(1, x, y, {20: 82})
        self.obj(211, x + 600, 15, {20: 82})

    def export(self, label, offset=OFFSET, beats=168):
        cols = []

        def reg(i, c, a=1, m=0):
            r, g, b = rgb(c)
            cols.append(f"1_{r}_2_{g}_3_{b}_4_-1_5_{m}_6_{i}_7_{num(a)}_8_1_15_1_18_0")

        for i, c in self.initial.items():
            reg(i, c)
        for (c, a, m, _), i in self.ch.items():
            reg(i, c, a, m)
        guide = "".join(
            f"{num(offset + b * T)}~{1 if b % 16 == 0 else 0.8}~" for b in range(0, beats + 1, 4)
        )
        head = row(
            {
                "kS38": "|".join(cols) + "|",
                "kA13": offset,
                "kA15": 1,
                "kA16": 1,
                "kA14": guide,
                "kA6": 1,
                "kA7": 1,
                "kA17": 1,
                "kA18": 0,
                "kS39": 0,
                "kA2": 0,
                "kA3": 0,
                "kA8": 0,
                "kA4": self.speed,
                "kA9": 0,
                "kA10": 0,
                "kA11": 0,
                **({"kA36": self.labels["floating spawn"]} if "floating spawn" in self.labels else {}),
            }
        )
        raw = (head + ";" + ";".join(map(row, self.ob)) + ";").encode()
        compressed = encode(gzip.compress(raw, compresslevel=6, mtime=0))
        xml = (
            f"<d><k>kCEK</k><i>4</i><k>k2</k><s>{TITLE}</s><k>k3</k><s>{encode(DESC.encode())}</s>"
            f"<k>k4</k><s>{compressed}</s><k>k23</k><i>3</i><k>k13</k><t /><k>k21</k><i>2</i><k>k16</k><i>1</i>"
            f"<k>k45</k><i>{SONG}</i><k>k50</k><i>51</i><k>k48</k><i>{len(self.ob)}</i><k>k72</k><t />"
            "<k>kI1</k><r>0</r><k>kI2</k><r>0</r><k>kI3</k><r>0.85</r><k>kI6</k><d /></d>"
        )
        path = Path(f"build/{label}.gmd")
        if path.exists() and path.read_text() != xml:
            raise ValueError("revision name already in use")
        path.write_text(xml)
        info = {
            "level": TITLE,
            "name": label,
            "objects": len(self.ob),
            "channels": len(self.ch),
            "groups": self.ng,
            "hd": sum(q.get(103, 0) for q in self.ob),
            "triggers": len(self.events),
            "raw": hashlib.sha256(raw).hexdigest()[:20],
        }
        print(info)
        Path(f"build/{label}.json").write_text(
            json.dumps({**info, "labels": self.labels, "events": self.events}, indent=1)
        )
