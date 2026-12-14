"""Original enamel movement signs for the pressure gate preview."""
from vectors import gem
from .atelier import blade

PAPER="fff5cf"
DAWN="131329"

def glyph(p,i,c):
    if i==12:
        p.rect(0,0,15,15,PAPER)
        p.rect(0,0,11,11,c,1)
        p.rect(0,0,7,7,DAWN,2)
    elif i==13:
        blade(p,0,0,17,21,PAPER,0,-90)
        blade(p,-6,0,11,12,DAWN,1,-90)
        blade(p,-1,0,6,10,c,2,-90)
    elif i==47:
        for a in (0,45,90,135):
            gem(p,0,0,21,10,c,0,a)
        p.dot(0,0,14,PAPER,1)
        p.dot(0,0,9,DAWN,2)
        gem(p,0,0,6,6,c,3)
    elif i==111:
        p.oval(0,2.4,14,12,PAPER)
        p.oval(0,2.4,10,8,c,1)
        p.oval(0,.1,22,6,PAPER,2)
        p.oval(0,-1,19,2.5,c,3)
        for t in (-1,0,1):
            p.oval(t*5,-5.4,2.4,3.7,PAPER,3,t*22)
    elif i==745:
        p.rect(-1,3,15,11,PAPER)
        p.rect(4,3,9,6.5,DAWN,1)
        p.rect(3,3,4,3,c,2)
        for k in (-1,1):
            p.line(k*3,-1,k*6,-7,3.7,PAPER,2)
            p.rect(k*6+1,-8,6.2,2.9,c,3)
    elif i==1331:
        gem(p,0,1,14,16,c)
        for k in (-1,1):
            p.line(0,0,k*8,6,2.3,PAPER,1)
            p.line(k*8,6,k*11,-4,2.1,PAPER,1)
            p.line(0,-1,k*5,-8,2.38,PAPER,1)
            p.rect(k*2,1,1.8,3,PAPER,3)
    elif i in (101,99):
        p.rect(0,0,6 if i==101 else 10,6 if i==101 else 10,PAPER,2)
        for a in (-1,1):
            blade(p,0,a*10,10,6,c,3,180 if (a>0)==(i==101) else 0)
    else:
        assert i in (286,287)
        for s in (-1,1):
            if i==286:
                gem(p,0,7*s,13,12,PAPER)
                gem(p,0,7*s,7,7,c,1)
            else:
                blade(p,0,10*s,10,5,c,2,180 if s>0 else 0)
        if i==287:
            gem(p,0,0,15,14,PAPER)
            gem(p,0,0,8,8,c,1)

