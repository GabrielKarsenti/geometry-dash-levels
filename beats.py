"""Measure onsets in music the game already has, or transient comparison audio."""

import io
import json
from pathlib import Path
from urllib.parse import unquote

import numpy as np
import requests
import soundfile as sf
from scipy import signal


def song(sid, remote=False):
    if not remote:
        return (Path.home() / f"Library/Caches/{sid}.mp3").read_bytes()
    rec = json.loads(Path(f"study/song{sid}.json").read_text())
    u = unquote(rec["10"])
    assert u.startswith("https://audio.ngfiles.com/")
    r = requests.get(u, timeout=30)
    r.raise_for_status()
    return r.content


def analyze(data):
    raw, sr = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
    a = raw.mean(axis=1)
    size = int(sr * 0.045)
    hop = int(sr / 200)
    z = np.lib.stride_tricks.sliding_window_view(a, size)[::hop]
    p = np.empty((len(z), size // 2 + 1), np.float32)
    window = np.hanning(size).astype(np.float32)
    for s in range(0, len(z), 2000):
        p[s : s + 2000] = np.abs(np.fft.rfft(z[s : s + 2000] * window))
    sec = np.arange(len(z)) * hop / sr + size / sr * 0.5
    db = np.log1p(p)
    d = np.maximum(0, np.diff(db, axis=0, prepend=db[:1]))
    env = d.sum(axis=1)
    env -= env.mean()
    ac = signal.correlate(env, env, mode="full", method="fft")[len(env) - 1 :]
    ac /= ac[0]
    lag = np.arange(len(ac)) * hop / sr
    tempos = np.arange(85, 191, 0.025)
    scores = sum(np.interp((60 / tempos) * k, lag, ac) for k in [1, 2, 3, 4, 6, 8, 12, 16])
    peaks = signal.find_peaks(scores, distance=200)[0]
    best = sorted(peaks, key=lambda i: -scores[i])[:6]
    bpm = round(float(tempos[best[0]]), 2)
    if abs(bpm - round(bpm)) < 0.12:
        bpm = round(bpm)
    T = 60 / bpm
    phase = -np.angle(np.sum(env * np.exp(-2j * np.pi * sec / T))) * T / (2 * np.pi)
    freqs = np.fft.rfftfreq(size, 1 / sr)
    bands = []
    for lo, hi in [(30, 140), (140, 600), (600, 4000), (4000, 14000)]:
        energy = np.sqrt((p[:, (freqs >= lo) & (freqs < hi)] ** 2).sum(axis=1))
        bands.append(energy / np.quantile(energy, 0.99))
    print(
        "duration",
        round(len(a) / sr, 2),
        "tempos",
        [(round(tempos[i].item(), 2), round(scores[i].item(), 2)) for i in best],
        "bpm",
        bpm,
        "phase",
        round(phase, 4),
    )
    return {"bpm": bpm, "T": T, "phase": float(phase), "duration": len(a) / sr}, sec, env, np.array(bands)


if __name__ == "__main__":
    for sid in [844658, 645593, 1582458, 923513, 735811, 1364449, 1237693, 477790]:
        print(sid, flush=True)
        try:
            data = song(sid, sid in [1364449, 1237693, 477790])
            result, t, env, bands = analyze(data)
            np.savez_compressed(f"study/energy{sid}.npz", t=t, env=env, bands=bands, **result)
            for a in [env, *bands[[0, 3]]]:
                vals = np.array([a[(t >= b) & (t < b + 2)].mean() for b in range(0, int(t[-1]), 2)])
                y = (vals - vals.min()) / (vals.max() - vals.min())
                print("".join(" ▁▂▃▄▅▆▇█"[int(x * 8)] for x in y)[:124])
        except (sf.LibsndfileError, requests.RequestException) as e:
            print(str(e))
