"""Additional public examples at the new difficulty, retaining measurements only."""

import base64
import gzip
import json
import time
from pathlib import Path

import requests

from research import portals, query, record, study

path = Path("study/demons.json")
if path.exists():
    out = json.loads(path.read_text())
else:
    out = {}
    for page in range(8):
        listing = query("getGJLevels21", type=6, page=page, total=0)
        levels, people, music = listing.split("#")[:3]
        who = {a.split(":")[0]: a.split(":")[1] for a in people.split("|") if ":" in a}
        for row in levels.split("|"):
            z = record(row)
            if z["18"] != "10" or z.get("43") not in ["0", "3", "4"] or z.get("15") != "3":
                continue
            out[z["1"]] = {
                "name": z["2"],
                "author": who.get(z["6"]),
                "position": int(z["19"]),
                "tier": ["Featured", "Epic", "Legendary", "Mythic"][int(z["42"])],
                "difficulty": {"3": "Easy", "4": "Medium", "0": "Hard"}[z["43"]],
            }
            print(z["1"], out[z["1"]], flush=True)
        time.sleep(1.5)
    path.write_text(json.dumps(out, indent=2))
if not any(x["difficulty"] == "Hard" for x in out.values()):
    listing = query(
        "getGJLevels21", type=4, page=0, total=0, diff=-2, star=1, featured=1, len=3, demonFilter=3
    )
    levels, people, music = listing.split("#")[:3]
    who = {a.split(":")[0]: a.split(":")[1] for a in people.split("|") if ":" in a}
    for row in levels.split("|")[:4]:
        z = record(row)
        assert z["18"] == "10" and z["43"] == "0" and z["15"] == "3" and int(z["19"]) > 0
        out[z["1"]] = {
            "name": z["2"],
            "author": who.get(z["6"]),
            "position": int(z["19"]),
            "tier": ["Featured", "Epic", "Legendary", "Mythic"][int(z["42"])],
            "difficulty": "Hard",
            "supplement": True,
        }
    path.write_text(json.dumps(out, indent=2))
for i, v in out.items():
    if "actual" in v:
        continue
    try:
        data = record(query("downloadGJLevel22", levelID=i).split("#")[0])
        assert data["1"] == i
        raw = gzip.decompress(base64.urlsafe_b64decode(data.pop("4") + "===")).decode()
        summary = study(raw)
        counts = {}
        seen = set()
        for row in raw.split(";")[1:]:
            q = record(row, ",")
            if "1" not in q:
                continue
            k = int(q["1"])
            if k in (
                286,
                287,
                101,
                1704,
                1751,
                3004,
                3005,
                747,
                2902,
                1755,
                1594,
                1917,
                2900,
                1935,
                3604,
                1346,
                1268,
                2067,
                2066,
            ):
                counts[k] = counts.get(k, 0) + 1
            if k in portals and float(q["2"]) > 0:
                seen.add(round(float(q["2"]) / 36))
        v.update(**summary, specials=counts, distinct_gate_x=len(seen))
        path.write_text(json.dumps(out, indent=2))
        print(
            i,
            v["name"],
            v["difficulty"],
            v["tier"],
            v["modes"],
            v["mode_types"],
            v["speeds"],
            counts.get(286, 0),
            v["actual"],
            flush=True,
        )
    except (AssertionError, ValueError, KeyError, OSError, requests.RequestException) as e:
        print(i, str(e)[:50])
    time.sleep(1.8)
