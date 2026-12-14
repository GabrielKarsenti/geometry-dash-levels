"""Silent real-time preview rendered solely from the exported vector objects.

A projection, not screen capture. The final gate leads into an estimated
completion arc informed by native game stills. No additional game inputs.
"""

import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import imageio_ffmpeg

from board import world
from canvas import T
from safe import sha
from view_motion import camera_y

from .atelier import OUT, contents
from .homecoming import STOP
from .proof import readback, still

# Match the Mac window's open play area. The final ship skims the
# baseline, so a 16:9 crop would lose the underside of its hull.
W, H = 1440, 928
FPS = 60
START = 181.0
END = STOP - 0.03


def load_stage(label):
    global stage
    stage = readback(label)


def draw_frame(j):
    beat = START + j / (FPS * T)
    zoom = world(stage, beat)[-1]
    margin = None
    if beat < stage.hide_at:
        margin = float(495 / zoom * H / W / 2 - abs(camera_y(stage, beat) - stage.m.at(beat)) - 18)
        assert margin > 12, (beat, margin)
    counts = []
    im = still(stage, beat, width=W, aspect=W / H, aa=2, counts=counts)
    assert im.size == (W, H) and im.mode == "RGB" and counts[0][1] > 620
    return im.tobytes(), margin


def publish(label):
    os.nice(4)
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    export = Path(f"build/{label}.gmd")
    receipt = json.loads(Path(f"checks/{label}-parity.json").read_text())
    assert receipt["new_decorated_sha256"] == contents(export)[1]
    scene = json.loads(Path(f"checks/{label}-sightlines.json").read_text())
    assert scene["issues"] == 0 and scene["masks"] == 0
    file = Path(f"checks/{label}-flight.mp4")
    temp = file.with_suffix(".tmp.mp4")
    frames = round((END - START) * T * FPS)
    cmd = [
        exe,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-framerate",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos,format=yuv420p",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "fast",
        "-crf",
        "16",
        "-g",
        str(FPS),
        "-movflags",
        "+faststart",
        "-metadata",
        "title=Ocean gate | Last flight",
        "-metadata",
        "comment=Silent offline projection of original level geometry. " + label,
        str(temp),
    ]
    clearance = []
    with (
        ProcessPoolExecutor(max_workers=3, initializer=load_stage, initargs=(label,)) as pool,
        subprocess.Popen(cmd, stdin=subprocess.PIPE) as worker,
    ):
        for offset in range(0, frames, 15):
            for frame, margin in pool.map(draw_frame, range(offset, min(offset + 15, frames))):
                clearance.append(margin)
                worker.stdin.write(frame)
        worker.stdin.close()
        assert worker.wait() == 0
    assert len(clearance) == frames
    n, seconds = imageio_ffmpeg.count_frames_and_secs(str(temp))
    assert n == frames and abs(seconds - n / FPS) < 0.02
    subprocess.run([exe, "-v", "error", "-xerror", "-i", str(temp), "-f", "null", "-"], check=True)
    temp.replace(file)
    out = OUT / "Previews" / "Last flight.mp4"
    pending = out.with_suffix(".staging")
    pending.write_bytes(file.read_bytes())
    pending.replace(out)
    assert sha(file.read_bytes()) == sha(out.read_bytes())
    record = {
        "name": label,
        "source": receipt["new_decorated_sha256"],
        "screen_capture": False,
        "projection": True,
        "audio": False,
        "frames": n,
        "min_margin_units": round(min(q for q in clearance if q is not None), 2),
        "fps": FPS,
        "runtime_sec": seconds,
        "resolution": [W, H],
        "start_sec": START * T,
        "last_frame_sec": START * T + (frames - 1) / FPS,
        "sun_center_frame": round((scene["final_flight"]["crossing_beat"] - START) * FPS * T),
        "sha256": sha(out.read_bytes()),
    }
    Path(f"checks/{label}-flight.json").write_text(json.dumps(record, indent=2))
    print(record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    publish(ap.parse_args().label)
