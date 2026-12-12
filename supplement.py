"""Add two daily videos distinct from the December Featured sample."""

import json
import time
from pathlib import Path

from research import analyze, query, record

p = Path("study/catalog.json")
data = json.loads(p.read_text())
if not Path("study/core.json").exists():
    Path("study/core.json").write_bytes(p.read_bytes())
levels, players = query("getGJLevels21", type=10, str="153235285,153477440").split("#")[:2]
who = {a.split(":")[0]: a.split(":")[1] for a in players.split("|") if ":" in a}
for row in levels.split("|"):
    e = record(row)
    print({k: v for k, v in e.items() if k in {"1", "2", "15", "18", "19", "42", "45", "35"}})
    data[e["1"]] = {
        "id": e["1"],
        "name": e["2"],
        "author": who.get(e["6"]),
        "stars": int(e["18"]),
        "tier": ["featured", "epic", "legendary", "mythic"][int(e.get("42") or "0")],
        "position": int(e["19"]),
        "listed_objects": int(e["45"]),
        "song": e.get("35"),
        "daily_extra": True,
    }
p.write_text(json.dumps(data, ensure_ascii=False, indent=2))
analyze()
for sid in [844658, 645593, 1582458, 923513, 735811, 1364449, 1237693, 477790]:
    try:
        rec = record(query("getGJSongInfo", songID=sid), "~|~")
        print(sid, rec.get("2"), rec.get("4"), rec.get("5"), str(rec.get("10", ""))[:84], flush=True)
        Path(f"study/song{sid}.json").write_text(json.dumps(rec, indent=2))
    except ValueError as exc:
        print(sid, "Unavailable", exc)
    time.sleep(1.3)
