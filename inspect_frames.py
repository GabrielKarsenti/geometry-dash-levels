import sys

from screen import Run

q = Run(sys.argv[1])
times = [float(v) * 0.46875 + 0.044 for v in sys.argv[4:]]
q.series(times, int(sys.argv[2]), int(sys.argv[3]))
