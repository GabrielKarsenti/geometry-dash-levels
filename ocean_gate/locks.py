"""Fixtures and feedback. One light circuit per real latch or matched pair.

A primary orb lights its own two terminal claws. The same signal illuminates
the receiver and the inlay on the retracting panel. Contact switches use the
exact sensor footprint. Cipher locks get their light only AFTER the decision.
"""

from collections import Counter
from dataclasses import dataclass

from layout import X

from .atelier import shape_size
from .motifs import INK

DOOR = (7, 9, 10, 11)
BONE = "ffdb94"


@dataclass(frozen=True)
class Socket:
    row: int
    u: int
    kind: str
    channel: int
    move: int
    opened: float
    parent: int


def flash(p, index, channel, cold=False, code=False):
    """Fire a separate, short material pulse from an existing opening cue."""
    move = p.builtins[index]
    c = "a3fff1" if cold else "ffea9f" if code else "fff5c7"
    r, g, b = bytes.fromhex(c)
    params = {
        20: 79,
        36: 1,
        51: channel,
        7: r,
        8: g,
        9: b,
        45: 0.048,
        46: 0.117 if code else 0.072,
        47: 0.30 if cold else 0.195,
        52: 0,
    }
    if move.get(62):
        params.update({62: 1, 57: move[57]})
    elif move.get(11):
        params.update({11: 1, 128: move[128], 129: move[129]})
    x = move[2] if not code else X(X.beat(move[2]) + 0.24)
    if move.get(11) or move.get(62):
        p.responses[len(p.ob)] = index
    p.obj(1006, x, move[3] if move.get(11) else 821, params)


def wire(p):
    from .atelier import simulation

    _, _, hits = simulation()
    p.responses = {}
    p.sockets = {}
    p.keys = {}
    p.gate_types = Counter()
    moves = {q[51]: idx for idx, q in enumerate(p.builtins) if q[1] == 901}
    labels = {v: k for k, v in p.labels.items()}
    signals = {}
    for j, o in enumerate(p.builtins):
        if o[1] != 207 or o[21] not in DOOR:
            continue
        gs = p.companions(o)
        if not gs:
            assert o[21] == 11
            continue
        (handle,) = gs
        index = moves[handle]
        event = p.builtins[index]
        assert not event[28] and event[29]
        u = -1 if event[29] > 0 else 1
        name = labels[handle]
        kind = (
            "flight"
            if o[21] in (9, 10)
            else "code"
            if o[21] == 11
            else "split"
            if name.startswith("iris ")
            else "key"
            if event.get(62)
            else "touch"
        )
        if kind == "flight":
            assert u == (1 if o[21] == 9 else -1)
        if kind == "code":
            assert u == -1
        pair = name.rsplit(" ", 1)[0] if kind in ("flight", "split") else name
        if pair not in signals:
            shade = "092937" if kind == "flight" else "000000" if kind == "code" else "123648"
            channel = p.locked("unseal | " + pair, shade, blend=True)
            flash(p, index, channel, kind == "flight", kind == "code")
            signals[pair] = channel
            p.gate_types[kind] += 1
        channel = signals[pair]
        if kind == "key":
            p.keys[event[2]] = channel
        p.sockets[j] = Socket(j, u, kind, channel, index, hits.get(index, X.beat(event[2])), handle)
    assert p.gate_types == {"flight": 5, "code": 11, "split": 5, "key": 25, "touch": 53}
    assert len(p.responses) == 83 and len(p.sockets) == 109
    assert len(p.keys) == 25


def key(p, channel):
    # The same physical switch illuminates the pearl and its door.
    # Two drops in the setting are the only marks on the outer rim.
    for s in (-1, 1):
        p.oval(s * 19.7, 0, 2.86, 8.35, INK, 10)
        p.oval(s * 19.8, 0, 1.95, 7.18, channel, 11)
        p.shape(1888, s * 20.45, 0, 22, 31, channel, 12, hd=True)


def receivers(p):
    from .pylons import mount

    # Beach foundations are already seated in the opening and last approach.
    assert hasattr(p, "pylons")
    p.sleeves = {}

    p.seats = {}
    p.wet_leaves = {}
    # Receivers are set behind the entire playfield. Nothing that projects
    # beyond a moving collider is painted as a touchable or a landing edge.
    for j, gate in p.sockets.items():
        q = p.builtins[j]
        e = p.builtins[gate.move]
        x, y = q[2], q[3]
        w, h = shape_size(q)
        u = gate.u
        tip = y + u * h / 2
        end = tip + e[29]
        shift = 0
        gg = None
        if x + w > p.end_x:
            gg = p.group("horizon | twin lintel " + str(j))
            shift = 150
            p.move(176.1, gg, shift, 0, 0.75)
        with p.place(x - shift, 0, z=-91, layer=38, g=[gg, p.gate_out] if shift else gg):
            mount(p, j, gate, shift)
            c = gate.channel
            if gate.kind == "code":
                p.shape(1888, 0, y, w * 4.1, h * 1.1, c, 4)
                p.rect(0, y + 33.9, 16, 1.74, c, 6)
                p.rect(0, y - 33.9, 16, 1.74, c, 6)
            else:
                p.shape(1888, 0, end, w * 3.6, 32, c, 3, hd=True)
                p.oval(0, end, w + 4, 3, c, 4)
                if gate.kind in ("key", "flight", "split"):
                    p.shape(1888, 0, (tip + end) * 0.5, w * 1.58, abs(tip - end) * 1.13, c, 1, hd=True)


def caplight(p, gate, w, h):
    u, c = gate.u, gate.channel
    yy = u * (h / 2 - 2.65)
    p.rect(0, yy, w * 0.88, 1.43, c, 27)
    p.shape(1888, 0, yy, w * 2.1, 22, c, 28, hd=True)
    if gate.kind in ("key", "flight", "split"):
        # A pair of dashes embedded in the foot, matching the orb ears.
        for t in (-1, 1):
            p.rect(t * w * 0.32, yy - u * 4.75, w * 0.072, 5.6, c, 27, hd=True)
    # The same contact that frees the player's path travels across the
    # engraved center. These are reflections on the actual moving door.
    for t in (-1, 1):
        x = t * (0.5 * w - 1.33)
        p.oval(x, yy - 0.246 * u * h, 1.26, h * 0.414, c, 25, hd=True)
        p.rect(x, yy - 0.025 * u * h, 1.73, 0.049 * h, c, 26)
    p.oval(0, yy - u * min(23, h * 0.34), w * 0.29, 1.72, c, 26, hd=True)
