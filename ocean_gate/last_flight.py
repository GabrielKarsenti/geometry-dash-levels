"""Silent real-time preview rendered solely from the exported vector objects.

Projected game geometry. The final gate leads into an estimated completion
arc informed by native game stills. No additional game inputs.
"""

import argparse
import json
import os
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import imageio_ffmpeg

from board import ease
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
CHAPTERS = {
    "flight": (181.0, STOP - 0.03, "Last flight"),
    "guardian": (93.25, 165.3, "The guardian"),
    "freedom": (155.56, 165.37, "The release"),
    "reef": (80.3, 88.9, "The reef"),
    "course": (0.0, STOP - 0.03, "Ocean gate"),
    "tide": (46.25, 68.89, "The tide"),
}


def load_stage(label, start):
    global stage, first
    stage = readback(label)
    first = start
    stage.zooms = [(t, q) for t, i, q in stage.tween if i == 1913]


def draw_frame(j):
    beat = first + j / (FPS * T)
    zoom = 0.8
    for t, q in stage.zooms:
        if t > beat:
            break
        amt = ease((beat - t) * T / q[10] if q[10] else 1, q.get(30, 0))
        zoom += amt * (q[371] - zoom)
    if beat < 0.002:
        zoom = 0.875
    margin = None
    if beat < stage.hide_at:
        margin = float(495 / zoom * H / W / 2 - abs(camera_y(stage, beat) - stage.m.at(beat)) - 18)
        assert margin > 12, (beat, margin)
    counts = []
    im = still(stage, beat, width=W, aspect=W / H, aa=2, counts=counts)
    assert im.size == (W, H) and im.mode == "RGB"
    if counts[0][1] <= 620:
        # In these two rests the outgoing plate is completely down before
        # the next appears. Require the designed foreground at the cut
        # and independently check contrast and highlights at full size.
        from PIL import ImageStat

        expected = {48: 519, 64: 472}
        anchor = round(beat)
        assert anchor in expected and abs(beat - anchor) < 0.015, (beat, counts)
        assert abs(counts[0][1] - expected[anchor]) < 10, (beat, counts)
        lum = im.convert("L")
        assert ImageStat.Stat(lum).stddev[0] > 25
        assert sum(lum.histogram()[185:]) > 1500
    return im.tobytes(), margin


def publish(label, chapter):
    start, end, title = CHAPTERS[chapter]
    os.nice(4)
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    export = Path(f"build/{label}.gmd")
    receipt = json.loads(Path(f"checks/{label}-parity.json").read_text())
    assert receipt["new_decorated_sha256"] == contents(export)[1]
    scene = json.loads(Path(f"checks/{label}-sightlines.json").read_text())
    assert scene["issues"] == 0 and scene["masks"] == 0
    file = Path(f"checks/{label}-{chapter}.mp4")
    temp = file.with_suffix(".tmp.mp4")
    frames = round((end - start) * T * FPS)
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
        f"title=Ocean gate | {title}",
        "-metadata",
        "comment=Silent offline projection of original level geometry. " + label,
        str(temp),
    ]
    clearance = []
    with (
        ProcessPoolExecutor(max_workers=3, initializer=load_stage, initargs=(label, start)) as pool,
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
    out = OUT / "Previews" / f"{title}.mp4"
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
        "chapter": title,
        "start_sec": start * T,
        "last_frame_sec": start * T + (frames - 1) / FPS,
        "sha256": sha(out.read_bytes()),
    }
    if chapter == "flight":
        record["sun_center_frame"] = round((scene["final_flight"]["crossing_beat"] - start) * FPS * T)
    Path(f"checks/{label}-{chapter}.json").write_text(json.dumps(record, indent=2))
    print(record)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("--chapter", choices=CHAPTERS, default="flight")
    args = ap.parse_args()
    publish(args.label, args.chapter)
