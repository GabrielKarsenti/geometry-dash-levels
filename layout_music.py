"""Change only the music thumb on Oceangate's Normal Mode pause screen."""

import subprocess
import sys
import time

from PIL import Image

from layout_normal import normal


def gold_pixel(r, g, b):
    return r > 134 and g > 94 and b < 114 and r > 1.9 * b


def thumb():
    with Image.open("view.png").convert("RGB") as im:
        gold = [x for x in range(110, 372) if gold_pixel(*im.getpixel((x, 417)))]
        assert len(gold) > 8 and max(gold) - min(gold) < 27, gold
        return round((min(gold) + max(gold)) / 2)


def set_music(on):
    normal()
    x = thumb()
    if on and x > 135 or not on and x <= 128:
        return
    for _ in range(3):
        subprocess.run(["./music", str(x), "203" if on else "118"], check=True)
        time.sleep(0.22)
        normal()
        x = thumb()
        if (on and x > 135) or (not on and x <= 128):
            print("Music", ("on" if on else "off"), x, flush=True)
            return
    raise RuntimeError(f"Check the in-game music thumb at {x}")


if __name__ == "__main__":
    assert sys.argv[1] in ("on", "off")
    set_music(sys.argv[1] == "on")
