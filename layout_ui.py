"""Navigate only from recognizable screens of our independent layout."""

import subprocess
import sys
import time

from nav import check, snap, state

checks = {
    "info": ("OGinfo", [(164, 48, 656, 89), (381, 291, 444, 350)]),
    "paused": ("OGpause", [(169, 55, 645, 86), (619, 302, 682, 352)]),
    "practice": (
        "TGpractice",
        [(169, 55, 645, 86), (247, 298, 302, 353), (303, 146, 513, 166), (619, 302, 682, 352)],
    ),
    "list": ("OGlist", [(138, 129, 460, 160), (588, 146, 675, 181)]),
}


def is_screen(im, key):
    if key == "menu":
        return state(im, "menu")
    if key == "practice" and is_screen(im, "paused"):
        # Both pause screens have the same title. Match the actual mode
        # label independently of the progress percentage and the music slider.
        return check(im, "TGpractice", (304, 145, 512, 167), 17)
    template, pairs = checks[key]
    return all(check(im, template, reg, tol=21) for reg in pairs)


def wait(key, *args, n=3):
    for j in range(n):
        im = snap(*args if j == 0 else [0.32])
        if is_screen(im, key):
            return im
    raise SystemExit(f"Inspect before continuing, expected {key}")


def quit_info():
    from safe import closed

    wait("info")
    subprocess.run(["./control", "quit"], check=True)
    for j in range(80):
        if (
            subprocess.run(
                ["pgrep", "-ix", "Geometry Dash"], check=False, capture_output=True
            ).returncode
            == 1
        ):
            break
        time.sleep(0.22)
    closed()


def finish():
    wait("paused")
    wait("info", "536,326", 0.61)
    quit_info()


def goto():
    wait("menu", n=10)
    wait("list", "590,262", 0.69, "137,143", 0.68)
    wait("info", "633,165", 0.66)


def ready():
    im = wait("info")
    im = wait("paused", "406,321", 0.669, "esc", 0.37)
    assert not is_screen(im, "practice")
    wait("practice", "274,326", 0.34, "esc", 0.36)


def again():
    wait("practice")
    im = wait("paused", "274,326", 0.42, "esc", 0.32)
    assert not is_screen(im, "practice")
    wait("practice", "274,326", 0.33, "esc", 0.32)


if __name__ == "__main__":
    for op in sys.argv[1:]:
        {"close": quit_info, "finish": finish, "goto": goto, "ready": ready, "again": again}[op]()
        print(op, flush=True)
