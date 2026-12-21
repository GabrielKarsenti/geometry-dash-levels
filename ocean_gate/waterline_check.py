"""Read back contact edges, continuous gate stilts and the opening changes."""
from pathlib import Path

from canvas import row
from layout import make
from layout_groups import compact, tags

from .atelier import contents, shape_size
from .drift import before_rests, rebuild
from .intervals import PRUNED, RELIEF, arrange


def verify_edits(actual_lines):
    old, original = make()
    before_rests(old,original)
    arrange(old, original, spacious=False)
    assert [row(o) for o in compact(old).ob] == contents(Path("build/SunsetW16AProjected.gmd"))[3]
    new, current = make()
    rebuild(new, current)
    assert [row(o) for o in compact(new).ob] == actual_lines
    assert current.touches==original.touches
    a=dict(zip(old.slots,old.ob,strict=True))
    z=dict(zip(new.slots,new.ob,strict=True))
    deleted=a.keys()-z.keys()
    changed={k for k in a.keys() & z.keys() if row(a[k])!=row(z[k])}
    extras=z.keys()-a.keys()
    assert not extras,extras
    assert changed==RELIEF.keys(),changed
    assert {k for k in deleted if a[k][1]!=901}==PRUNED,deleted
    kept={g for v in z.values() for g in tags(v)}
    assert all(a[k][51] not in kept for k in deleted-PRUNED)
    for k,(dx,dy,r) in RELIEF.items():
        q=a[k]
        assert z[k][1]==1707 and row(z[k])== row({**q,2:q[2]+dx,3:q[3]+dy,32:r/13.5})
    return {"retired_obstacles":sorted(PRUNED),"retired_movements":sorted(deleted-PRUNED),"resized_hazards":sorted(RELIEF),"inputs_preserved": len(current.touches)}


def edges(p,k,o,parts):
    u,both,style = p.landing_edges[k]
    assert o[1]==207
    shift = 150 if any(v[1]==901 and v.get(28)==150 for v in parts) else 0
    x,y=o[2]-shift,o[3]
    w,h=shape_size(o)
    faces = [v for v in parts if v[1]==211 and not v.get(103) and not v.get(6) and abs(x-v[2])<.003 and abs(w-shape_size(v)[0])<.01]
    # The interior must be faceted. Permit only narrow strokes on a full span.
    assert all(shape_size(v)[1]<3.5 for v in faces),(k,faces)
    for sign in ((u,-u) if both else (u,)):
        tip=y+sign*h/2
        assert any(.55<shape_size(v)[1]<3.5 and abs(v[3]+sign*shape_size(v)[1]/2-tip)<.01 for v in faces),(k,style,tip,x,w,faces)
    return True


def pilings(p,rows,lead,posts):
    for s,v in zip((-1,1),posts,strict=True):
        x,rise,foot,lo,hi=p.sills[lead,s]
        assert abs(v.x-x)<.002 and abs(v.y-foot-4)<.002 and v.rows==(lo,hi)
        assert v.side==1 and v.edge<-485 and v.body
        top=rows[hi]
        assert top[1]==211 and abs(top[2]-x)<.002 and not top.get(103)
        half=shape_size(top)[1]/2
        assert top[3]+half>rise+2 and top[3]-half<foot-2
        start=rise
        for q in [top]+[rows[k] for k in v.body]:
            assert not q.get(103) and q[1]==211 and not q.get(6) and abs(q[2]-x)<.002
            # Identical global alpha keys are split across draw batches.
            # All motion parents, on the other hand, must match exactly.
            assert set(tags(q))-set(p.foreground)==set(tags(top))-set(p.foreground)
            assert bool(set(tags(q)) & set(p.foreground))==bool(set(tags(top)) & set(p.foreground))
            r=shape_size(q)[1]/2
            assert q[3]+r>=start-.002 and q[3]-r<start, (v,q)
            start=q[3]-r
        assert start<v.edge,(v,start)

