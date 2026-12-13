"""Low-detail staging. Keep complete silhouettes. Thin the distant layers as units."""


def simplify(p):
    far = {
        v
        for k, v in p.labels.items()
        if (k.endswith(".0") and k.startswith(("the narrows ", "residences ")))
        or k
        in (
            "gulls 0",
            "gulls 2",
            "foliage",
            "rising pearls 0",
            "rising pearls 2",
            "rising pearls 4",
            "jet stream 1",
        )
        or (k.startswith("winds ") and k.endswith(".1"))
    }
    pivots = {q[71] for q in p.ob if q[1] in (1346, 2067)}
    pivots.update(q[51] for q in p.ob if q[1] == 3027)
    ferns = {p.labels["inverse gardens"], p.labels["jade aqueduct"]}
    assert far
    for o in p.ob:
        if o[1] not in p.shape_id or o.get(103):
            continue
        groups = {int(g) for g in str(o.get(57, 0)).split(".")}
        if groups & far:
            o[103] = 1
        elif not (groups & pivots):
            # No symbols, lines of rigging, leaves made of seams, or player markers.
            size = p.shape_id[o[1]]
            w, h = sorted([size * o[128], size * o[129]])
            if (o[20] in (5, 6, 7, 8, 11, 13) or (groups & ferns)) and (
                o[1] in (3621, 211, 3624)
                and w * h < 23
                and h < 13
                and not (o[20] == 6 and o[21] == p.ink["lit"])
            ):
                o[103] = 1
