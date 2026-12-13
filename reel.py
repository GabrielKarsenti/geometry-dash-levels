"""Create the offline preview by decoding the selected export. No game resources are used."""

import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from time import perf_counter

import imageio_ffmpeg

from canvas import T
from inspect_release import bind, decode_file
from render_plan import render
from route import SCENES

DEST = Path("checks/finals")
FPS = 60
W, H = 1600, 1000


def chapters(path):
    out = [
        ";FFMETADATA1",
        "title=Tideglass",
        "comment=Offline route simulation using original vector geometry. Silent.",
    ]
    for j, (a, name) in enumerate(SCENES):
        end = SCENES[j + 1][0] if j < 7 else 168
        out += [
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={round(a * T * 1000)}",
            f"END={round(end * T * 1000)}",
            "title=" + name,
        ]
    path.write_text("\n".join(out) + "\n")


def run(label):
    os.nice(4)
    DEST.mkdir(parents=True, exist_ok=True)
    source = Path("build") / f"{label}.gmd"
    p, obs, raw = decode_file(source)
    fingerprint = hashlib.sha256(raw.encode()).hexdigest()
    assert fingerprint == json.loads(Path(f"checks/{label}-audit.json").read_text())["digest"]
    print(bind(p, obs, False), flush=True)
    path = DEST / "Tideglass.mp4"
    temp = DEST / "reel-stage.mp4"
    meta = DEST / "chapters.ffmeta"
    chapters(meta)
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    n = round(168 * T * FPS)
    assert n == 4725
    command = [
        exe,
        "-hide_banner",
        "-v",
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
        "-f",
        "ffmetadata",
        "-i",
        str(meta),
        "-map",
        "0:v:0",
        "-map_metadata",
        "1",
        "-map_chapters",
        "1",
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
        "-preset",
        "fast",
        "-crf",
        "17",
        "-threads",
        "4",
        "-g",
        "90",
        "-force_key_frames",
        ",".join(str(T * b) for b, _ in SCENES),
        "-movflags",
        "+faststart",
        "-an",
        str(temp),
    ]
    proc = subprocess.Popen(command, stdin=subprocess.PIPE)
    t0 = perf_counter()
    with (DEST / "frames.csv").open("w") as f:
        record = csv.writer(f)
        record.writerow(["frame", "beat", "on_screen", "lights"])
        try:
            for j in range(n):
                b = max(0.025, j / (FPS * T))
                counts = []
                im = render(p, b, W, aspect=W / H, counts=counts)
                assert im.size == (W, H)
                proc.stdin.write(im.tobytes())
                record.writerow([j, round(b, 5), *counts[0][1:]])
                if j % 225 == 0:
                    print(j, round(perf_counter() - t0, 1), flush=True)
                    f.flush()
        finally:
            proc.stdin.close()
            code = proc.wait()
    assert code == 0
    temp.replace(path)
    probe = subprocess.run(
        [
            exe,
            "-hide_banner",
            "-xerror",
            "-i",
            str(path),
            "-map",
            "0:v:0",
            "-threads",
            "2",
            "-f",
            "null",
            "-",
            "-progress",
            "pipe:1",
        ],
        capture_output=True,
        check=True,
        text=True,
    )
    (DEST / "moviecheck.txt").write_text(probe.stderr + "\n" + probe.stdout)
    desc = dict(line.split("=", 1) for line in probe.stdout.splitlines() if "=" in line)
    assert int(desc["frame"]) == n, desc
    assert "00:01:18.75" in probe.stderr and "1600x1000" in probe.stderr and "60 fps" in probe.stderr
    assert all(name in probe.stderr for _, name in SCENES)
    print(
        "decoded",
        n,
        path.stat().st_size,
        "bytes",
        fingerprint,
        round(perf_counter() - t0, 1),
        flush=True,
    )


if __name__ == "__main__":
    run(sys.argv[1])
