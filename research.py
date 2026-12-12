"""Read public level listings and reduce public strings to non-reconstructive statistics."""

import base64
import csv
import gzip
import json
import statistics as stats
import sys
import time
from collections import Counter
from pathlib import Path

import requests


def record(s, sep=":"):
    a = s.rstrip(sep).split(sep)
    return dict(zip(a[::2], a[1::2]))


def query(service, **options):
    assert service in {"getGJLevels21", "downloadGJLevel22", "getGJSongInfo"}
    resp = requests.post(
        "https://www.boomlings.com/database/" + service + ".php",
        data={"gameVersion": 22, "binaryVersion": 45, "secret": "Wmfd2893gb7", **options},
        headers={"User-Agent": ""},
        timeout=32,
    )
    resp.raise_for_status()
    if len(resp.content) < 10:
        raise ValueError(resp.text[:100])
    return resp.text


def catalog():
    result = {}
    for i in range(6):
        s = query("getGJLevels21", type=6, page=i, total=0)
        levels, people, _music = s.split("#")[:3]
        who = {a.split(":")[0]: a.split(":")[1] for a in people.split("|") if ":" in a}
        for row in levels.split("|"):
            e = record(row)
            if int(e["18"]) not in (6, 7, 8, 9) or e.get("15") != "3":
                continue
            result[e["1"]] = {
                "id": e["1"],
                "name": e["2"],
                "author": who.get(e["6"]),
                "stars": int(e["18"]),
                "tier": ["featured", "epic", "legendary", "mythic"][int(e.get("42") or "0")],
                "position": int(e["19"]),
                "listed_objects": int(e["45"]),
                "song": e.get("35"),
            }
        time.sleep(1.8)
    Path("study/catalog.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
    for a in result.values():
        print(*a.values())


names = {
    int(a[0]): a[1]
    for a in csv.reader(Path("sources/objects.csv").read_text().splitlines())
    if a and a[0].isdigit()
}
triggers = {k for k, v in names.items() if "Trigger" in v}
portals = {12, 13, 47, 111, 660, 745, 1331, 1933}
speeds = {200, 201, 202, 203, 1334}
cams = {1913, 1914, 1916, 2015, 2062, 2901, 2925}


def study(raw):
    header, *obj = raw.split(";")
    header = record(header, ",")
    palette = {
        k["6"]: k for k in (record(c, "_") for c in header.get("kS38", "").split("|")) if "6" in k
    }
    ids = Counter()
    channels = Counter()
    layers = Counter()
    groups = set()
    high = glow = 0
    grid = Counter()
    art = 0
    editor = set()
    orders = set()
    for item in obj:
        if not item:
            continue
        o = record(item, ",")
        if "1" not in o:
            continue
        k = int(o["1"])
        ids[k] += 1
        if k in triggers:
            continue
        art += 1
        u = int(float(o.get("2", 0)) // 540)
        grid[u] += 1
        editor.add(o.get("20", "0"))
        orders.add((o.get("24", "0"), o.get("25", "0")))
        layers[o.get("24", "default")] += 1
        for key in ["21", "22"]:
            if o.get(key):
                channels[o[key]] += 1
        if "57" in o:
            groups.update(o["57"].split("."))
        high += o.get("103") == "1"
        glow += "glow" in names.get(k, "").lower()
    gridvals = [v for k, v in sorted(grid.items()) if k >= 0]

    def total(ks):
        return sum(ids[k] for k in ks)

    return {
        "actual": ids.total(),
        "trigger_count": total(triggers),
        "colors_defined": len(palette),
        "colors_assigned": len(channels),
        "groups": len(groups - {"0", ""}),
        "layers": len(layers),
        "z_combos": len(orders),
        "editor_layers": len(editor),
        "glow": glow,
        "high_detail": high,
        "blending": sum(c.get("5") == "1" for c in palette.values()),
        "color": ids[899],
        "pulse": ids[1006],
        "move": ids[901],
        "rotate": ids[1346],
        "alpha": ids[1007],
        "scale": ids[2067],
        "spawn": ids[1268],
        "camera": total(cams),
        "grad": ids[2903],
        "shader": total(range(2904, 2925)),
        "area": total(range(3006, 3022)),
        "modes": total(portals),
        "speeds": total(speeds),
        "mode_types": len(portals & ids.keys()),
        "jump_rings": sum(
            n for k, n in ids.items() if "Orb" in names.get(k, "") and "Glow" not in names[k]
        ),
        "median_18blocks": int(stats.median(gridvals)),
        "p90_18blocks": int(stats.quantiles(gridvals, n=10, method="inclusive")[-1]),
        "highest_chunk": max(gridvals),
        "colors_common": [
            "#" + "".join("{:02x}".format(int(palette[j].get(key, "0"))) for key in "123")
            for j, _ in channels.most_common(15)
            if j in palette and "9" not in palette[j]
        ][:6],
        "z_layers": dict(layers),
        "common": [names.get(k, k) for k, n in ids.most_common(7)],
        "start_speed": header.get("kA4"),
        "offset": header.get("kA13"),
    }


def analyze():
    data = Path("study/metrics.json")
    results = json.loads(data.read_text()) if data.exists() else {}
    for i, meta in json.loads(Path("study/catalog.json").read_text()).items():
        if i in results:
            continue
        try:
            response = record(query("downloadGJLevel22", levelID=i).split("#")[0])
            assert response["1"] == i
            summary = study(
                gzip.decompress(base64.urlsafe_b64decode(response.pop("4") + "===")).decode()
            )
            results[i] = {**meta, "age": response.get("28"), "version": response.get("5"), **summary}
            print(
                i,
                meta["name"],
                meta["tier"],
                summary["actual"],
                summary["pulse"],
                summary["median_18blocks"],
                flush=True,
            )
            data.write_text(json.dumps(results, ensure_ascii=False, indent=2))
        except (ValueError, KeyError, OSError, requests.RequestException) as exc:
            print("Failed", i, str(exc)[:120], flush=True)
        time.sleep(2)


if __name__ == "__main__":
    if "catalog" in sys.argv:
        catalog()
    if "analyze" in sys.argv:
        analyze()
