from pathlib import Path
p=Path("develop.py")
s=p.read_text()
s=s.replace('''    r.platform(29.37, 38.87, 182, kind="split", depth=52)
    r.platform(30.49, 38.78, 310, -1, "inverted")
    times = [30, 31.125, 32.25, 33.375, 34.625, 35.75, 36.875, 38]''','''    # The first two levers are short and the third opens into a much deeper well.
    r.platform(29.37, 31.90, 210, kind="split", depth=96)
    r.platform(31.90, 38.87, 182, kind="split", depth=52)
    r.platform(30.335, 30.79, 310, -1, "inverted")
    r.platform(30.79, 32.53, 282, -1, "inverted")
    r.platform(32.53, 38.78, 310, -1, "inverted")
    times = [30, 31, 32.3125, 33.3125, 34.625, 35.75, 36.875, 38]''')
s=s.replace('''        h = 0 if s > 0 else 130''','''        cross=114 if j<2 else 130
        h = 0 if s > 0 else cross''')
s=s.replace('''            u = 310 if s > 0 else 182
            r.mark(b, u - 13 * s, -90 * s, "spider")
            r.spikes(b + (e - b) * 0.5, u, 3 if j != 1 else 2, -s, 0.91)''','''            u = (310,210,282,182)[j]
            r.mark(b, u - 13 * s, -90 * s, "spider")
            r.spikes(b + (e - b) * 0.5, 310 if j==2 else u, 3 if j not in (1,2) else 2, -s, 0.91)''')
s=s.replace('''        r.shaft.append((b, h, 130 - h, s))''','''        r.shaft.append((b, h, cross - h, s))''')
p.write_text(s)
p=Path("rails.py")
s=p.read_text()
i=s.index('            for b in (29.6')
e=s.index('            return',i)
z=s[i:e].replace("31.125, 32.25, 33.375","31, 32.3125, 33.3125").replace('''                p.rect(x, -26, 38''','''                if abs(x)>w/2:continue
                if d>60:
                    for side in (-1,1):
                        p.line(x+side*26,-d/2+16,x+side*54,-d/2+27,2.6,au,3)
                        p.line(x+side*26,-d/2-16,x+side*54,-d/2-27,2.6,au,3)
                p.rect(x, -26, 38''').replace('x, -26,','x, -d/2,').replace(' * 8), -26,',' * 8), -d/2,')
s=s[:i]+z+s[e:]
p.write_text(s)
