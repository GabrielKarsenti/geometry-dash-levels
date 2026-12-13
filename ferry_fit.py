from pathlib import Path
def change(name,f,t):
 p=Path(name)
 s=p.read_text()
 assert s.count(f)==1
 p.write_text(s.replace(f,t))
change("hardcraft.py",'''def revoice(r):
    # The counterweight''','''def revoice(r):
    for q in r.blocks:
        if abs(X.beat(q.l)-164.05)<0.001:
            q.r=X(165.33)
            q.kind="ferry"
            q.depth=29
    # The counterweight''')
change("hardware.py",'''        a.dy = 0
        if (''','''        a.dy = 0
        if a.kind=="ferry":
            a.g=p.group("last ferry")
            p.move(164.56,a.g,0,0,5.24,lock=True)
            continue
        if (''')
change("rails.py",'''    with p.place(a.x, a.y, g=a.g, z=-10, layer=22), mirrored(p, vertical=a.up < 0):
        if a.kind == "gallery":''','''    if a.kind=="ferry":
        from skiff import launch
        launch(p,a)
        return
    with p.place(a.x, a.y, g=a.g, z=-10, layer=22), mirrored(p, vertical=a.up < 0):
        if a.kind == "gallery":''')
change("audit_motion.py",'''        self.sides = defaultdict(list)''','''        self.sides = defaultdict(list)
        self.relx={}
        for at,i,d in p.events:
            if i==901 and d.get(58) and d[51]==p.labels.get("last ferry"):
                finish=X(at+d[10]/T)
                self.relx[d[51]]=self.x-np.clip(self.x-X(at),0,finish-X(at))''')
change("audit_motion.py",'''            for k in range(int((a.l - 20) // 100), int((a.r + 20) // 100) + 1):''','''            hi=a.r if a.g not in self.relx else self.x[-1]
            for k in range(int((a.l - 20) // 100), int((hi + 20) // 100) + 1):''')
change("audit_motion.py",'''                    if l <= x + rad - 0.01 and r >= x - rad + 0.01''','''                    if l-rad+.01 <= (self.relx[gg][j] if gg in self.relx else x) <= r+rad-.01''')
change("clearance.py",'''            s = near(m, x, w + 39)
            if not len(m.x[s]):
                continue
            B = m.b[s]
            Xs = m.x[s]''','''            track=m.relx.get(g,m.x)
            s = slice(*np.searchsorted(track,(x-w-39,x+w+39)))
            if not len(track[s]):
                continue
            B = m.b[s]
            Xs = track[s]''')
