"""Navigate to the current layout only when its title or pause is recognizable."""

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

from layout_attempt import active
from layout_normal import normal
from layout_ui import goto, is_screen, wait


def enter():
    wait("info")
    im = wait("paused", "406,321", 1.16, "esc", 0.35)
    assert not is_screen(im, "practice")


def identify():
    if not active():
        raise SystemExit("Game inactive")
    subprocess.run(["./hud"], check=True)
    with Image.open(Path("checks/hudtest.png")) as snap:
        im = snap.convert("RGB")
    if is_screen(im, "paused"):
        normal()
    elif is_screen(im, "info"):
        enter()
    elif is_screen(im, "menu"):
        goto()
        enter()
    elif is_screen(im, "list"):
        wait("info", "633,165", 0.66)
        enter()
    else:
        # Progress outline and opening floor palette of the current layout.
        p = np.asarray(im)
        if (
            np.mean(p[23, 260:560, :]) > 168
            and np.mean(p[413:430, 50:770, 2]) > 70
            and np.mean(p[403:468, 60:680, 0]) < 65
            and active()
        ):
            subprocess.run(["./control", "esc", ".42"], check=True)
            normal()
        else:
            raise SystemExit("Inspect the game before continuing")


if __name__ == "__main__":
    identify()
