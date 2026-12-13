from layout_ui import again, is_screen, ready, wait
from nav import snap, state

im = snap()
if state(im, "info"):
    im = wait("list", "39,54", 0.65)
if is_screen(im, "list"):
    im = wait("info", "631,165", 0.66)
if is_screen(im, "info"):
    ready()
elif is_screen(im, "practice"):
    again()
else:
    raise SystemExit("inspect UI")
