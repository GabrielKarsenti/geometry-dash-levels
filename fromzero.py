from nav import want,snap,state,check
import subprocess
import sys
im=snap()
if state(im,'list'):
    want('info','632,165',.53)
    im=snap()
if state(im,'info'):
    want('paused','406,320',1.18,"esc",.36)
    im=snap()
if state(im,'paused') and check(im,'pausedpractice',(245,301,302,354),22):
    want('paused','275,328',.55,"esc",.33)
    im=snap()
if not state(im,'paused') or check(im,'pausedpractice',(246,300,298,352),23):
    raise SystemExit('Look at GD')
want('paused','275,328',.47,'esc',.32)
subprocess.run([sys.executable,"playlive.py","0",sys.argv[1] if len(sys.argv)>1 else '167.98','.034','retry',*sys.argv[2:]],check=True)
