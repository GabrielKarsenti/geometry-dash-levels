"""Estimate visible pulse timing relative to the beat, excluding spawn/touch and off-path triggers."""

import base64
import gzip
import json
import time
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks

from research import query, record, speeds


def measure(i, sid):
    rec = record(query("downloadGJLevel22", levelID=i).split("#")[0])
    raw = gzip.decompress(base64.urlsafe_b64decode(rec.pop("4") + "===")).decode()
    h, *obs = raw.split(";")
    header = record(h, ",")
    begin = int(header.get("kA4", 0))
    offset = float(header.get("kA13", 0))
    cols = []
    for obj in obs:
        o = record(obj, ",")
        if "1" not in o or o.get("62") == "1":
            continue
        k = int(o["1"])
        if k in (899, 1006, 1913, 2067, 901, 2905, 2909, 2910) and o.get("11") == "1":
            continue
        if (
            k
            in (
                899,
                1006,
                36,
                141,
                1333,
                1594,
                1704,
                1751,
                1022,
                1330,
                140,
                35,
                67,
                84,
                1935,
                1917,
                2900,
                1934,
                1913,
                2067,
                901,
                2905,
                2909,
                2910,
            )
            or k in speeds
        ):
            cols.append((float(o["2"]), k, o.get("13") == "1"))
    vel = {201: 311.58, 200: 251.16, 202: 387.42, 203: 468.0, 1334: 576}
    p = np.load(f"study/energy{sid}.npz")
    t, env, T = p["t"], p["env"], float(p["T"])
    indices = find_peaks(env, distance=18, prominence=np.std(env) * 0.5)[0]
    av = []
    result = {
        "bpm": float(p["bpm"]),
        "initial_offset": offset,
        "specials": sum(o[1] in {1935, 1917, 2900, 1934} for o in cols),
    }
    for checked in [False, True]:
        x0, clock, rate = 0, offset, vel[[201, 200, 202, 203, 1334][begin]]
        c = []
        for x, k, ch in sorted(cols):
            if x < 0:
                continue
            instant = clock + (x - x0) / rate
            if k in speeds:
                if ch or not checked:
                    x0, clock, rate = x, instant, vel[k]
                continue
            if not 0 <= instant < t[-1]:
                continue
            c.append((k, instant))
        signals = {}
        for label, ks in [
            ("pulse", [1006]),
            ("orb", [36, 141, 1333, 1594, 1704, 1751, 1022, 1330]),
            ("motion", [1913, 2067, 901, 2905, 2909, 2910, 899]),
        ]:
            ts = np.unique([round(m, 2) for k, m in c if k in ks])
            if len(ts) < 3:
                continue
            q = np.array(
                [
                    np.mean([np.min(np.abs(t[indices] - s - d)) for s in ts])
                    for d in np.arange(-0.25, 0.255, 0.005)
                ]
            )
            phase = np.mean(np.exp(2j * np.pi * ts / (T / 2)))
            signals[label] = {
                "unique": len(ts),
                "coherence_eighth": round(abs(phase).item(), 3),
                "mean_onset_distance_ms": round(1000 * q[50]),
                "offset_of_closest_fit_ms": int(np.argmin(q)) * 5 - 250,
                "mean_control_ms": round(1000 * np.mean(q)),
            }
        av.append(signals)
    result["all_speeds"], result["checked_only"] = av
    print(
        i,
        result["bpm"],
        result["initial_offset"],
        result["specials"],
        result["checked_only"],
        flush=True,
    )
    return result


if __name__ == "__main__":
    outcomes = {}
    for i, sid in [(153539972, 1364449), (153230896, 1237693), (153275632, 477790)]:
        outcomes[i] = measure(i, sid)
        time.sleep(1.25)
    Path("study/sync.json").write_text(json.dumps(outcomes, indent=2))
