"""Assemble one project revision. A rehearsal Start Position prevents verification."""

import sys

from canvas import Canvas
from route import X, camera, layout_report, rehearsal, score, solids


def build(label, base=0, stage="layout"):
    p = Canvas(X, 1)
    r = score()
    layout_report(r)
    if stage != "release":
        y = 15
        if base in [131, 131.25, 131.4]:
            y = 45
        p.start(max(X(base), 0.01), y, 0, X.speed(base))
    import tunnel

    tunnel.sections(r)
    import hardware

    hardware.assemble(p, r)
    solids(p, r)
    hardware.register(p, r, stage in ["layout", "grid"])
    tunnel.mechanics(p, r)
    import carillon

    carillon.place(p, r, stage in ("layout", "grid"))
    camera(p)
    if stage in ["layout", "grid"]:
        rehearsal(p, r, True)
        tunnel.wire(p, r)
    else:
        from illustrate import decorate

        decorate(p, r)
    if stage not in ("test", "release"):
        p.wall(X(171))
    if stage == "release":
        from detail import simplify

        simplify(p)
        # Retire animation work that has no visible target in low detail.
        live = {int(g) for ob in p.ob if 57 in ob and not ob.get(103) for g in str(ob[57]).split(".")}
        for ob in p.ob:
            if ob[1] in (901, 1007, 1346, 2067) and ob[51] not in live:
                assert 11 not in ob
                ob[103] = 1
    p.route = r
    if label:
        p.export(label)
    return p


if __name__ == "__main__":
    build(
        sys.argv[1],
        float(sys.argv[2]) if len(sys.argv) > 2 else 0,
        sys.argv[3] if len(sys.argv) > 3 else "layout",
    )
