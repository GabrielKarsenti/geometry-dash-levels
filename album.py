"""Record the first complete build and both settings of the final export at matching timecodes."""

import base64
import gzip
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

if "first" in sys.argv:
    sys.path.insert(0, "design/history/world01")

from canvas import T, row
from compose import build
from render_plan import render

DEST = Path("delivery/frames")
MOMENTS = [13.72, 30.235, 47.79, 69.265, 90.56, 105.61, 137.69, 166.65]
CUES = [4.79, 19.33, 44.24, 67.93, 93.52, 104.84, 135.23, 166.67]


def main(first):
    DEST.mkdir(parents=True, exist_ok=True)
    label = "world01" if first else "TideglassFINAL"
    xml = ET.fromstring(Path(f"build/{label}.gmd").read_bytes())
    d = {a.text: b.text or b.tag for a, b in zip(xml[::2], xml[1::2])}
    rows = gzip.decompress(base64.urlsafe_b64decode(d["k4"] + "===")).decode().split(";")[1:-1]
    p = build(None, 0, "release")
    assert list(map(row, p.ob)) == rows
    views = ["first"] if first else ["final", "low", "story"]
    for v in views:
        for i, b in enumerate(CUES if v == "story" else MOMENTS):
            frame = render(p, b, 1008, aa=2, ld=(v == "low"))
            frame.save(DEST / f"{v}-{i}.webp", quality=93, method=5)
    if not first:
        for name, b in [("evening", 92.63), ("vessel", 165.95), ("clock", 1.75)]:
            render(p, b, 1440, aa=2).save(DEST / f"{name}.webp", quality=94)
        render(p, 118.9167, 1008, aa=2).save(DEST / "top-final.webp", quality=94)
        acts = []
        prev = None
        for j, b in enumerate(p.m.b):
            tag = tuple(mode for mode in p.m.modes[:, j] if mode)
            if tag != prev:
                acts.append([round(float(b * T), 3), " + ".join(tag)])
                prev = tag
        assert len(p.m.r.touches) == 143
        keys = [[round(b * T, 4), round(d * T, 4)] for b, d in sorted(p.m.r.touches)]
        Path("delivery/timeline.json").write_text(
            json.dumps({"acts": acts, "keys": keys, "beats": MOMENTS, "zoom": CUES})
        )
    else:
        render(p, 118.9167, 1008, aa=2).save(DEST / "top-first.webp", quality=94)
    print(label, len(rows), len(views))


if __name__ == "__main__":
    main("first" in sys.argv)
