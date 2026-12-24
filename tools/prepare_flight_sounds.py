"""Edit locally generated OpenAI Sound takes for the Godot game.

The source WAVs stay in the ignored private production folder. This only
cuts, levels, fades, combines, and encodes existing recordings. It never
downloads audio, uses a microphone or opens an audio device.
"""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "artifacts/grand-prix/world-tour/sound"
SOURCES = PROJECT / "private"
OUT = ROOT / "godot/art/flight"
RATE = 48000
WORLD = ("eldorado", "lava", "frost", "fjord", "forest", "falls",
         "dunes", "meadow", "lantern", "whale")
FFMPEG = ["ffmpeg", "-nostdin", "-loglevel", "error", "-threads", "1", "-filter_threads", "1"]
FLAGS = 0x08004000 if os.name == "nt" else 0


def excerpt(take, start, end):
    with wave.open(str(SOURCES / (take + ".wav"))) as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (2, 2, RATE):
            raise ValueError(f"{take} must be stereo 48 kHz PCM16")
        f.setpos(round(start*RATE))
        count = round((end-start)*RATE)
        x = np.frombuffer(f.readframes(count), "<i2").reshape(-1, 2) / 32768.
        if len(x) != count or not np.any(x):
            raise ValueError(f"Empty or incomplete {take} at {start}")
        return x


def level(x, target=-14., bed=False):
    # Use a short-window RMS to retain the real attack of percussive recordings.
    block = RATE//20
    windows = x[:len(x)//block*block].reshape(-1, block*2)
    loudest = np.mean(windows**2, axis=1).max() ** .5
    ref = np.mean(x**2)**.5 if bed else loudest
    return x*min(10**(target/20.) / max(1e-8, ref), .81/np.abs(x).max())


def loop(x, overlap=.56):
    # The last sample leads naturally to the first: both originally straddle
    # the same edit in the source. Crossfade away from the loop boundary.
    n = round(overlap*RATE)
    out = x[n:].copy()
    weight = np.linspace(0., 1., n)[:, None]
    out[-n:] = out[-n:]*np.sqrt(1.-weight)+x[:n]*np.sqrt(weight)
    return out


def shot(x, fade=.07):
    n = min(round(fade*RATE), len(x)//3)
    x = x.copy()
    x[:96] *= np.linspace(0., 1., 96)[:, None]
    x[-n:] *= np.linspace(1., 0., n)[:, None]
    return x


def encode(name, x, bed=False, wing=False):
    frames = len(x)
    if not np.isfinite(x).all() or np.max(np.abs(x)) < 1e-6:
        raise ValueError("Invalid recording for "+name)
    filters = ["highpass=f=32"]
    if bed:
        # A single loud splash or bird call shouldn't bury the whole location.
        # Filter a continuous loop and keep only its steady-state middle pass.
        x = x * (10**(-23./20.) / np.mean(x**2)**.5)
        x = np.tile(x, (3, 1))
        filters += ["alimiter=limit=0.68:attack=5:release=100:level=0:latency=1",
                    f"atrim=start_sample={frames}:end_sample={frames*2}", "asetpts=PTS-STARTPTS"]
    else:
        x = level(x)
        if wing:
            filters += ["highshelf=f=950:g=3.2",
                        "alimiter=limit=0.79:attack=3:release=65:level=0:latency=1"]
    path = OUT / (name + (".ogg" if bed else ".wav"))
    audio = ["-c:a", "libvorbis", "-q:a", "6"] if bed else ["-c:a", "pcm_s16le"]
    # Filter inaudible DC/rumble, and keep the original stereo field.
    cmd = FFMPEG + ["-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2",
                    "-i", "pipe:0", "-af", ",".join(filters), "-map_metadata", "-1",
                    *audio, str(path)]
    subprocess.run(cmd, input=x.astype("<f4").tobytes(), check=True, creationflags=FLAGS)
    return dict(name=path.name, seconds=round(frames/RATE, 4),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    result = []
    for name in WORLD:
        result.append(encode(name, loop(excerpt(name, .04, 9.98), .38 if name=="whale" else .74), True))
    for name, start, end in (("breeze", .55, 6.27), ("rush", 8.35, 15.63),
                             ("buffet", 24.65, 31.62)):
        result.append(encode(name, loop(excerpt("air", start, end)), True))
    spray = level(excerpt("spray", .21, 7.46), -21., True)
    mist = level(excerpt("air", 16.6, 23.85), -23., True)
    result.append(encode("spray", loop(spray+mist), True))
    for name, src, start, end in [
        ("charge", "reward", .02, 1.4), ("brake", "brake", .04, 1.22),
        ("boost", "motion", .21, 2.57), ("gate", "motion", 2.99, 4.34),
        ("bead", "motion", 5.066, 5.68), ("count", "motion", 16.079, 16.46),
        ("latch", "motion", 14.09, 14.48), ("go", "crowd", 0., 2.51),
        ("lap", "crowd", 3.005, 5.74), ("finish", "crowd", 7.096, 11.96),
        ("fold", "crowd", 12.95, 14.07),
        ("call_dragon", "creatures", .088, 1.68), ("call_phoenix", "creatures", 3.094, 4.55),
        ("call_tiger", "creatures", 6.078, 7.15),
    ]:
        result.append(encode(name, shot(excerpt(src, start, end), .16)))
    # The actual downbeat moves air first. Align a different tactile layer
    # over each take, preserving the leading edge of the leather or feathers.
    for name, a, b, c, d, trim in [
        ("dragon_a", .057,.61,.14,.61,-2.), ("dragon_b", 2.052,2.63,1.983,2.60,-3.),
        ("phoenix_a", 4.161,4.65,5.62,6.05,-2.), ("phoenix_b", 6.17,6.64,8.95,9.51,-2.),
        ("tiger_a", 8.034,8.67,10.049,10.5,-3.), ("tiger_b", 10.067,10.63,8.067,8.57,-6.),
    ]:
        air = level(shot(excerpt("wings", a, b)))
        touch = level(shot(excerpt("texture", c, d)), -14.+trim)
        n = max(len(air), len(touch))
        take = np.pad(air, ((0, n-len(air)), (0, 0))) + np.pad(touch, ((0, n-len(touch)), (0, 0)))
        result.append(encode(name, take, wing=True))
    report = PROJECT / "qa"
    report.mkdir(exist_ok=True)
    (report/"audio-assets.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(f"PASS exported {len(result)} recordings for Godot")


if __name__ == "__main__":
    prepare()
