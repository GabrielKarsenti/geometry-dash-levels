import sys
from pathlib import Path
from tempo import plan
from route import score
base, stop, lead = map(float,sys.argv[1:4])
action=sys.argv[4] if len(sys.argv)>4 else "retry"
plan("live",score().touches,stop,base,lead,action,extra=[(.2,"move 565 261")])
p=Path("checks/live.plan")
s=p.read_text().replace(" down\n"," press 565 261\n").replace(" up\n"," release 565 261\n")
p.write_text(s)
