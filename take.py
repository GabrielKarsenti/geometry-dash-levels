"""Record a timed test of the currently installed rehearsal using game controls only."""

import base64
import gzip
import json
import re
import subprocess
import sys
from pathlib import Path

import nav
from route import X, score
from tempo import T, plan


def test(name, base=0, stop=169, fps=8, width=813, shift=0):
    label = json.loads(Path("checks/current.json").read_text())["label"]
    data = Path(f"build/{label}.gmd").read_text()
    raw = gzip.decompress(
        base64.urlsafe_b64decode(re.search(r"<k>k4</k><s>([^<]+)", data)[1] + "===")
    ).decode()
    positions = re.findall(";1,31,2,([^,]+)", raw)
    assert len(positions) == 1 and abs(float(positions[0]) - X(base)) < 0.02, positions
    r = score()
    lead = 0.034 + shift * 0.001
    plan(name, r.touches, stop, base=base, lead=lead)
    duration = lead + (stop - base) * T + 0.4
    nav.want("paused")
    subprocess.run(
        ["./tape", name, str(duration), str(fps), str(int(width)), f"checks/{name}.plan"],
        check=True,
        timeout=duration + 50,
    )
    Path(f"runs/{name}/take.json").write_text(
        json.dumps({"build": label, "base": base, "stop": stop, "width": width, "lead": lead})
    )
    nav.want("paused")


if __name__ == "__main__":
    test(sys.argv[1], *map(float, sys.argv[2:]))
