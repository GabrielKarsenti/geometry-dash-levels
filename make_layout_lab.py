"""Isolate the new playable branch and the control experiment from Tideglass."""
from pathlib import Path
def derive(src,dst,replacements):
    s=Path(src+".py").read_text()
    for a,b in replacements:
        assert a in s,a
        s=s.replace(a,b)
    Path(dst+".py").write_text(s)
derive("hardware","layout_hw",[
    ("    hardpoints(r)","    hardpoints(r)\n    from layout import sculpture\n    sculpture(r)"),
    ("from interlock import fit","from layout import fit"),
    ("    counterweights(r)","    counterweights(r)\n    from layout import finish_wheels\n    finish_wheels(r)"),
])
derive("audit_motion","layout_motion",[
("    r = score()\n    p = Canvas(X, 1)\n    sections(r)\n    hardware.assemble(p, r)\n    solids(p, r)\n    hardware.register(p, r, False)\n    mechanics(p, r)\n    carillon.place(p, r, False)\n    camera(p)", "    from layout import make\n    p, r = make(draw=False)"),
("lane = 1 if 29 < X.beat(event.x) < 38 and event.y > 200 else 0", "lane = int(getattr(event,'second',False))"),
("if abs(delta) > 26 or abs(x - orb.x) > 26:", "if abs(delta) > 12 * orb.d.get(129,orb.d.get(32,1)) + a.radius or abs(x-orb.x) > 12*orb.d.get(128,orb.d.get(32,1)) + a.radius:"),
("310 if 28 < b < 39 else HEIGHT","(270 / 0.777 if 28 < b < 39 else 270 / 0.812 if 72.9 < b < 79 else HEIGHT)"),
("                                fail((\"in air\", at, idx), a.mode, round(a.y, 1), round(a.vy))","                                if idx and a.mode in ('cube','robot'):\n                                    continue\n                                fail(('in air', at, idx), a.mode, round(a.y, 1), round(a.vy))"),
])
derive("clearance","layout_sweep",[
("from audit_motion import", "from layout_motion import"),
("if idx and (not 27.3 < B[0] < 40 and not 101.3 < B[0] < 120):","if idx and (not 27.3 < B[0] < 40 and not 71.8 < B[0] < 80 and not 101.3 < B[0] < 120):"),
])
derive("stress","layout_stress",[
("from audit_motion import","from layout_motion import"),("from clearance import","from layout_sweep import"),
("max_workers=3","max_workers=5"),
])
derive("sensitivity","layout_phase",[
("from audit_motion import","from layout_motion import"),("from clearance import","from layout_sweep import"),
("max_workers=3","max_workers=5"),
])
derive("carillon","layout_locks",[
("return X(self.b + (0.442 if self.b < 100 else 0.38))","return X(self.b + (0.46 if self.b < 100 else 0.35))"),
("    for box in r.musicboxes:", "    for box in r.musicboxes:"),
("0.87,", "1.10,"),
])
p=Path("layout_locks.py")
s=p.read_text()
s=s[:s.index("def compose(r):")]+s[s.index("def place(p,"):]
s=s[:s.index("                if floor == k.answer:")]+"""                if floor == k.answer:
                    # The gate is entirely open once an icon can reach it. 
                    # Keep a clear checkpoint even if the teleport carries a flip.
                    p.move(k.b-0.12,gate,0,82,0.26,ease=3)
"""
p.write_text(s)

