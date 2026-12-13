import numpy as np
from audit_motion import Motion, X

def trial(at):
    m=Motion().run()
    skip=Motion().run(skip=[at])
    late=Motion().run(offsets={at:24})
    rr=np.where((m.b>at-.52)&(m.b<at+1.07))[0]
    dx=m.x[rr]-X(at)
    y=m.ys[0,rr]
    Y=skip.ys[0,rr]
    yt=late.ys[0,rr]
    res=[]
    for x in range(16,91,1):
        for v in np.arange(min(y)+27,max(y)+48,1):
            d=np.maximum(0,np.abs(dx-x)-15)
            hit=lambda h: np.hypot(d,np.maximum(0,np.abs(h-v)-15)).min()
            r=min(34,int(hit(y)-6),int(hit(yt)-2))
            if r<15:continue
            res.append((r-hit(Y)-abs(r-27)*.13,X.beat(X(at)+x),v,r,round(hit(y)-r,1),round(hit(yt)-r,1)))
    print(at,np.round(max(res),3))
for b in [6.75,18.46,27.065,88.995,128.48,147.5]:
 trial(b)
