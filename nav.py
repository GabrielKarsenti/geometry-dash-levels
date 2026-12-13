"""Use only the active Steam GD window. Match this project's menu before each group of clicks."""

import subprocess
import sys
import time

import numpy as np
from PIL import Image


def snap(*events):
    for j in range(4):
        r = subprocess.run(
            ["./view.sh", *(map(str, events) if not j else [".4"])], check=False, timeout=20
        )
        if r.returncode == 0:
            break
    else:
        raise SystemExit("Window capture failed")
    return Image.open("view.png").convert("RGB")


def check(img, ref, rect, tol=15):
    with Image.open(f"checks/{ref}.png") as target:
        assert img.width == target.width and abs(img.height - target.height) <= 5
        delta = np.abs(
            np.array(img.crop(rect), dtype=np.float32)
            - np.array(target.convert("RGB").crop(rect), dtype=np.float32)
        )
        return delta.mean() < tol


def state(img, key):
    if key == "menu":
        return check(img, key, (553, 235, 617, 286)) and check(img, key, (371, 222, 446, 278))
    if key == "list":
        return check(img, "list01", (133, 133, 354, 163)) and check(img, "list01", (587, 145, 676, 186))
    if key == "info":
        return check(img, key, (273, 43, 531, 91)) and check(img, key, (357, 281, 451, 350))
    if key == "paused":
        return check(img, key, (274, 51, 531, 84), 27) and check(img, key, (619, 302, 682, 352), 15)
    raise ValueError(key)


def want(key, *events, n=2):
    for i in range(n):
        img = snap(*events if i == 0 else [0.45])
        if state(img, key):
            print(key, flush=True)
            return
    raise SystemExit("Unexpected game UI. Inspect view.png")


def openinfo():
    want("menu", n=12)
    want("list", "590,262", 0.68, "137,143", 0.7)
    want("info", "633,165", 0.7)


def pause():
    want("paused", "406,320", 2.1, "esc", 0.42)


def close():
    want("paused")
    want("info", "539,326", 0.65)
    subprocess.run(["./control", "quit"], check=True)
    for _ in range(130):
        if (
            subprocess.run(
                ["pgrep", "-ix", "Geometry Dash"], capture_output=True, check=False
            ).returncode
            == 1
        ):
            break
        time.sleep(0.2)
    else:
        raise SystemExit("waiting for game exit")
    subprocess.run([sys.executable, "safe.py", "audit"], check=True)


if __name__ == "__main__":
    for cmd in sys.argv[1:]:
        {"info": openinfo, "pause": pause, "quit": close, "check": lambda: want("paused")}[cmd]()
