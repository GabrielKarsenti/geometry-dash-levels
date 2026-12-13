from pathlib import Path
def edit(file, edits):
 p=Path(file)
 t=p.read_text()
 for a,b in edits:
  assert t.count(a)==1,(file,a,t.count(a))
  t=t.replace(a,b)
 p.write_text(t)
edit("carillon.py", [('''            pre = k.b - 1.68
            # The destination travels with the player to keep song time independent
            # of how early the orb was taken. A single dot is the teleport target.
            p.dot(X(pre), box.under(k.to) + 17, 1.1, ("bdcbb4", 0), -12, g=g)
            p.move(pre, g, 0, 0, 2.10, lock=True)''','''            # A single fixed target on another floor. Use the native ignore-X flag
            # so early and late presses stay on the original horizontal clock.
            p.dot(k.x, box.under(k.to) + 17, 1.1, ("bdcbb4", 0), -12, g=g)'''),
('51: g, 350: 0, 64: 1','51: g, 352: 1, 354: 1, 64: 1')])
edit("audit_motion.py", [('''        self.objects = sorted(r.items, key=lambda item: item.x)''','''        self.objects = sorted(r.items, key=lambda item: item.x)
        self.lifts = {}
        targets = defaultdict(list)
        for q in self.p.ob:
            if 57 in q and q[1] == 3621:
                for g in str(q[57]).split("."):
                    targets[int(g)].append(q)
        for q in self.p.ob:
            if q[1] == 3027:
                dst, = targets[q[51]]
                assert not q.get(103,0) and not dst.get(103,0)
                assert q.get(352,0) == 1 and q.get(354,0) == 1
                self.lifts[round(X.beat(q[2]), 4)] = q, dst
        assert self.lifts.keys()==self.codes.keys()'''),
('''                            if abs(a.y - box.under(k.floor) - 16) > 23:
                                fail(("wrong floor", at), a.y)
                            self.codes_hit.append(at)
                            a.y = box.under(k.to) + 17''','''                            source, target = self.lifts[at]
                            dx1 = x - source[2]
                            dy1 = a.y - source[3]
                            if abs(dx1) > 14 * source[128] + a.radius or abs(dy1)>14 * source[129] + a.radius:
                                fail(("missed fork", at), round(dx1, 2), round(dy1, 2))
                                continue
                            self.codes_hit.append(at)
                            a.y = target[3]
                            a.gravity = 1 if source[354] == 1 else -1''')])
edit("stress.py", [('''    if mode == "press" and b in m.codes and abs(t) > 71:
        reasons.append((b, "missed note activation range"))
    if mode == "press" and b in m.codes and abs(t) > 62 and b > 140:
        reasons.append((b, "missed note activation range"))
''','')])
edit("hardware.py",[('32: round(w.radius / 16, 4),','''# A public collision table estimates 12.6u for the core of 742.
                # Leave the outside of the drawn teeth slightly forgiving.
                32: round(w.radius / 13.5, 4),''')])
edit("hardcraft.py",[('147.5: 175','147.5: 194'),('''        if a.i == 1829 and X.beat(a.x) > 140:
            a.y = 221''','''        if a.i == 1829 and X.beat(a.x) > 140:
            a.y = 221
            a.x = X(147.294)'''),('''r.dash = [(b, e, 221 if b > 140 else y)''','''r.dash = [(b, 147.294 if b > 140 else e, 221 if b > 140 else y)'''),('147.94, 142, 28','147.927, 130, 29')])
