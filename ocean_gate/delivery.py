"""Small offline art book and motion checks from decoded level properties."""

import argparse
import csv
import json
from itertools import pairwise
from pathlib import Path

import numpy as np
from PIL import Image

from board import world
from canvas import T
from layout import X
from render_plan import montage
from safe import sha
from view_motion import camera_y

from .atelier import OUT, SCENES
from .homecoming import STOP as END
from .proof import readback, still

SHOTS = [
    (0.73, "Bay"),
    (19.4, "Causeway"),
    (34.65, "Koi"),
    (43.1, "Dive"),
    (55.49, "Riptide"),
    (65.19, "Undertide"),
    (90.32, "Manta"),
    (97.375, "Guardian"),
    (116.57, "Palace"),
    (133.88, "Whales"),
    (145.37, "Daybreak"),
    (167.63, "Return"),
    (187.95, "Horizon"),
    (192.3, "Wingbeat"),
    (205.8, "Home"),
]


def review(p, label):
    # Count projected visible primitives and light changes. These are scene
    # complexity proxies only. Model render speed cannot stand in for GD FPS.
    samples = []
    for i in range(round(END * 2)):
        b = 0.125 + 0.5 * i
        fields = {"beat": b, "run_time": round(b * T, 5)}
        for setting, ld in (("full", False), ("low", True)):
            count = []
            rgb = np.asarray(still(p, b, width=288, ld=ld, aspect=1.55, counts=count), dtype=float)
            y = rgb @ np.asarray([0.2126, 0.7152, 0.0722])
            fields[setting + "_visible"] = count[0][1]
            fields[setting + "_glow"] = count[0][2]
            fields[setting + "_luma"] = round(y.mean(), 2)
        samples.append(fields)
    path = Path(f"checks/{label}-light.csv")
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=samples[0].keys())
        writer.writeheader()
        writer.writerows(samples)
    rows = []
    for (start, name), (end, _) in pairwise([*SCENES, (END, "")]):
        frames = [q for q in samples if start <= q["beat"] < end]
        light = [q["full_luma"] for q in frames]
        peaks = [max(q[k + "_visible"] for q in frames) for k in ("full", "low")]
        beats = [
            X.beat(q[2]) for q in p.ob if q[1] == 1006 and X(start) - 0.002 <= q[2] < X(end) - 0.002
        ]
        assert len({round(t * 2) for t in beats}) >= 2
        row = [
            name,
            round(start * T, 3),
            round(end * T, 3),
            len(frames),
            len(beats),
            min(light),
            max(light),
            *peaks,
        ]
        print(row, flush=True)
        rows.append(row)
    cards = {}
    for box in p.route.musicboxes:
        group = p.labels[box.name + " memory"]
        margin = []
        for k in range(86):
            b = box.reveal + k * 0.05
            _, groups, axes, zoom = world(p, b)
            if groups[group][2] < 0.99:
                continue
            scale = np.prod([s for _, _, s in axes.get(group, [])])
            first = box.name == "Undertide"
            y = (283 if first else 284) + groups[group][1]
            w = (43 * len(box.notes) + 125) * scale
            cy = camera_y(p, b)
            # Compare the whole O/X strokes, including the right and left labels.
            x = 88 + groups[group][0] + X(box.reveal) - X(b)
            assert x + w * 0.5 < 0.651 * 495 / zoom and x - w * 0.5 > -0.349 * 495 / zoom
            for aspect in [1.55, 16 / 9]:
                margin.append(cy + 495 / zoom / aspect / 2 - y - 15.5 * scale)
            assert y - 26.5 * scale > p.m.at(b) + 10
        assert min(margin) > 0
        cards[box.name] = float(round(min(margin), 2))
    data = {"rows": rows, "code_top_min_margin": cards, "frames_per_mode": len(samples)}
    Path(f"checks/{label}-scenes.json").write_text(json.dumps(data, indent=2))
    print("Code clearance", cards)


def publish(p, label):
    gallery = OUT / "Previews"
    gallery.mkdir(exist_ok=True, parents=True)
    path = Path(f"build/{label}.gmd")
    info = json.loads(Path(f"checks/{label}-art.json").read_text())
    assert sha(path.read_bytes()) == info["file_sha256"]
    assert info["physics"]["ready"] and info["physics"]["input"]["course"] == info["revised_projection"]
    assert len(SHOTS) == len(SCENES)
    for b, name in SHOTS:
        img = still(p, b, width=1672, aspect=1672 / 941, aa=2)
        file = gallery / (name + ".png")
        img.save(file)
        with Image.open(file) as check:
            assert check.size == (1672, 941)
            check.verify()
    for ld in [False, True]:
        montage(
            p,
            [
                0.73,
                19.4,
                34.65,
                43.1,
                55.49,
                65.19,
                90.32,
                97.375,
                105.636,
                116.57,
                133.88,
                145.37,
                150.24,
                167.63,
                187.95,
                192.25,
                195.91,
                205.8,
            ],
            w=524,
            n=3,
            aa=2,
            aspect=16 / 9,
            ld=ld,
            name=gallery / ("Low detail.png" if ld else "Scenes.png"),
        )
    montage(
        p,
        [185, 186.68, 187.96, 189.34, 191.56, 192.27, 194.03, 196.4, 201.65, 205.82],
        w=715,
        n=2,
        aa=2,
        aspect=1.55,
        name=gallery / "Last flight.png",
    )
    montage(
        p,
        [
            90.32,
            96.31,
            97.375,
            99.76,
            99.97,
            100.56,
            128.34,
            128.67,
            129.09,
            158.93,
            159.28,
            161.00,
            164.55,
            187.18,
            191.48,
        ],
        w=618,
        n=3,
        aa=2,
        aspect=1.55,
        name=gallery / "The three seals.png",
    )
    # Read-across triptychs. Every column has the same scale and framing.
    # The second row shows both lanes at split, the third is the rapid combo.
    montage(
        p,
        [9.8, 10.38, 10.66, 28.52, 28.9, 29.22, 78.94, 79.16, 79.70, 93.22, 93.60, 93.87],
        w=560,
        n=3,
        aa=2,
        aspect=1.55,
        name=gallery / "Portals.png",
    )
    montage(
        p,
        [
            0.04,
            22.48,
            46.06,
            64.83,
            71.55,
            73.11,
            89.35,
            90.52,
            99.95,
            146.1,
            152.23,
            154.2,
            159.55,
            171.76,
            185.12,
        ],
        w=540,
        n=3,
        aa=2,
        aspect=1.55,
        name=gallery / "Screen motion.png",
    )
    for title, beats in [
        (
            "The hunt",
            [
                97.31,
                100.238,
                103.52,
                111.31,
                117.61,
                124.74,
                129.13,
                133.13,
                134.25,
                140.97,
                145.72,
                147.18,
                152.55,
                157.29,
                158.83,
            ],
        ),
        ("The release", [158.7, 158.99, 159.32, 159.63, 160.1, 160.57, 161.0, 161.84, 164.55]),
        ("Ocean life", [6.1, 25.05, 34.64, 39.2, 56, 82.15, 84, 105.2, 139.46, 146.67, 158.67, 165.31]),
    ]:
        montage(p, beats, w=642, n=3, aa=2, aspect=1.55, name=gallery / (title + ".png"))
    assert (OUT / "Ocean gate.gmd").read_bytes() == path.read_bytes()
    print("Published", info["level_sha256"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("--gallery", action="store_true")
    args = ap.parse_args()
    p = readback(args.label)
    if args.gallery:
        publish(p, args.label)
    else:
        review(p, args.label)
