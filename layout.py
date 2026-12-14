"""Oceangate. Independent one-button arrangement for the full Aura cue."""

import sys
from pathlib import Path

import canvas
import layout_channels as channels
import layout_cut as cut
import layout_hw as hw
import layout_locks as locks
import layout_return as reprise
import layout_sunset as sunset
import layout_tide as flight
import score_cuts
import tunnel
from canvas import Canvas, T
from hardcraft import Axle
from route import X, camera, score

TITLE = "Oceangate"
DESC = ""
import layout_duet as duet


def down(r, b, y):
    r.orb(b, y, 3004)
    r.items[-1].d[6] = 180


def solo(r):
    r.orb(90.46, 94, 141)
    r.orb(91, 105, 1330)
    r.orb(94.5, 77, 84)
    r.platform(94.54, 95.40, 187, -1, "inverted")
    down(r, 95.125, 172)
    r.spikes(95.412, 187, 1, -1, 0.79)
    r.orb(121.50, 83, 141)
    r.orb(159, 189, 1330)
    # An automatic launch sets one stable height under the dash.
    r.touches = [(t, d) for t, d in r.touches if t != 161]
    r.marks = [q for q in r.marks if abs(X.beat(q[0]) - 161) > 0.01]
    r.spines = [q for q in r.spines if abs(X.beat(q[0]) - 161.44) > 0.02]
    r.pad(160.875, 0)
    cut.dash(r, 161.5, 157, 0, 0.772, 157)
    cut.snap(r, 162.5, 127, 30)
    r.spikes(161.96, 30, 2, 1, 0.74)
    # Keep all memory choices. Give the first cluster of spider beats
    # a swing instead of a very short fourth pair.
    for o in r.items:
        b = round(X.beat(o.x), 4)
        if o.i in (1330, 3004, 36, 141, 84, 1022, 1333, 1751, 1704):
            o.d[32] = (
                1.14
                if b in (3.25, 6.75, 9, 14.125, 25.735, 57, 62.625, 85.625, 95.125, 126.5, 160.62)
                else 0.92
            )
    r.touches.sort()


def sculpture(r):
    r.forms = [
        f for f in r.forms if f.kind == "wing" and (f.b < 13 or 40 < f.b < 46.5 or 131 < f.b < 136)
    ]
    r.doors = []
    for f in r.forms:
        f.height -= (1 if f.height > 0 else -1) * (10 if 41 <= f.b < 47 else 4)
    import layout_flight

    layout_flight.refit(r)
    flight.geometry(r)
    reprise.geometry(r)
    assert not any(f.kind == "fin" for f in r.forms)
    r.wheels = [
        w
        for w in r.wheels
        if not (
            w.b < 10
            or 17.21 < w.b < 21.03
            or 28 < w.b < 39.5
            or 46.66 < w.b < 63.4
            or 72.84 < w.b < 78.95
            or 90.52 < w.b < 90.61
            or 94 < w.b < 119.56
            or 140.25 < w.b < 143.84
            or w.b > 164
        )
    ]
    for w in r.wheels:
        if 41 < w.b < 48.5:
            w.radius *= 0.78
        if abs(w.b - 41.98) < 0.01 or abs(w.b - 44.53) < 0.01:
            w.y -= 6
        if 16.4 < w.b < 16.56:
            w.y += 14
        if 84.7 < w.b < 84.9:
            w.y -= 7
        if 121.5 < w.b < 121.7:
            w.y = 184
        if 161.89 < w.b < 161.93:
            w.y = 213
            w.radius = 23
        if 93.50 < w.b < 93.59:
            w.y += 28
            w.radius = 21
        if 9.9 < w.b < 10.2:
            w.y -= 21
    duet.drums(r)
    for b, y, s in [
        (90.58, 154, 26),
        (94.623, 22, 16),
        (95.34, 102, 20),
        (159.56, 146, 34),
        (162.47, 207, 24),
        (161.87, 95, 21),
        (162.784, 98, 11),
    ]:
        r.wheels.append(Axle(X(b), y, s, "axle", -30 if y < 80 else 37))


def finish_wheels(r):
    r.wheels = [w for w in r.wheels if not (46.66 < w.b < 63.43 or abs(w.b - 116.038) < 0.0001)]
    for w in r.wheels:
        if 90.37 < w.b < 90.54 or 156.72 < w.b < 156.81:
            w.radius *= 0.74
        if 85.82 < w.b < 85.96:
            w.x += 7
            w.radius *= 0.77
        if 64 < w.b < 68 or 152.5 < w.b < 155:
            w.radius *= 0.88

    from layout_tuning import gates

    gates(r)
    cut.wheels(r)
    flight.wheels(r)
    import layout_sluice

    layout_sluice.install(r)
    sunset.wheels(r)


def fit(p, r):
    # A receiver in one player's path opens a gate for the partner.
    flight.door(p, r)
    r.bolts = duet.latches() + reprise.latches() + cut.latches() + flight.latches() + sunset.latches()
    from layout_valves import REPLACED, mount

    r.bolts = [k for k in r.bolts if k.read not in REPLACED]
    mount(p, r)
    for j, k in enumerate(r.bolts):
        k.group = p.group(f"latch {j + 1}")
        channels.solid_rect(
            p,
            X(k.gate),
            k.root + k.sense * k.height / 2,
            16,
            k.height,
            p.labels["natural surfaces"],
            k.group,
        )
        p.obj(
            901,
            X(k.read),
            k.y,
            {
                11: 1,
                36: 1,
                20: 81,
                10: k.duration * T,
                30: 3,
                85: 2,
                28: 0,
                29: k.delta + {153.61: 19, 170.66: -27}.get(k.read, 0),
                51: k.group,
                128: {14.11: 0.61, 46.976: 0.50, 159.432: 0.78}.get(k.read, 1.12),
                129: {14.11: 0.65, 45.03: 1.28, 46.976: 0.70, 96.92: 2.1}.get(k.read, 1.04),
            },
        )


def make(draw=True):
    X.__init__(score_cuts.SPEED_MAP)
    p = Canvas(X, 1)
    r = score()
    duet.first(r)
    duet.second(r)
    solo(r)
    score_cuts.rephrase(r)
    flight.route(r)
    reprise.route(r)
    # Cancel an unintended jump from a still-held black orb. These J
    # blocks do not affect fresh presses and never touch a memory lane.
    for b, y in [
        (6.93, 45),
        (9.71, 75),
        (18.63, 75),
        (20.76, 105),
        (89.13, 45),
        (128.68, 105),
    ]:
        r.item(1813, b, y, {128: 1.70, 129: 1.10})
    cut.route(r)
    for item in r.items:
        if 161.48 < X.beat(item.x) < 162.51 and item.i in (3004, 1704):
            item.d[32] = 1.16
        if item.i == 12 and 93.6 < X.beat(item.x) < 93.64:
            item.d[129] = 1.90
    tunnel.sections(r)
    hw.assemble(p, r)
    import layout_flight

    layout_flight.arm(r)
    hw.solids(p, r)
    hw.register(p, r, False)
    channels.install(p, r)
    from layout_current import channels as tideways

    tideways(p, r)
    locks.place(p, r, False)
    camera(p)
    # Keep the camera steady through the paired drop gates.
    p.ob = [o for o in p.ob if not (o[1] == 1913 and abs(o[2] - X(54)) < 0.01)]
    p.events = [v for v in p.events if v[:2] != (54, 1913)]
    p.zoom(174.0, 0.775, 2.0)
    if draw:
        from layout_direct import draw as draw_layout
        from layout_pack import prepare

        p.prepared = prepare(p)
        draw_layout(p, r)
    p.route = r
    return p, r


def publish(label, base=None):
    canvas.TITLE = TITLE
    canvas.DESC = DESC
    p, r = make()
    if label.endswith("Check"):
        assert base is None and not any(q[1] == 31 for q in p.ob)
        p.wall(X(score_cuts.END + 3))
    if base is not None:
        p.start(max(X(base), 0.01), 45 if base == 131 else 15, 0, X.speed(base))
        p.wall(X(score_cuts.END + 3))
    # Empty descriptions are omitted from the native level dictionary.
    from layout_safe import strip_desc

    prior = Path(f"build/{label}.gmd")
    if prior.exists():
        raise FileExistsError(label)
    from layout_groups import compact

    compact(p).export(label, beats=score_cuts.END)
    prior.write_bytes(strip_desc(prior.read_bytes()))
    Path(f"build/{label}.clicks").write_text("".join(f"{b:.10g} {d:.10g}\n" for b, d in r.touches))


if __name__ == "__main__":
    publish(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None)
