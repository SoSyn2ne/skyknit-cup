"""Encode and check a 30 fps World Tour capture without playing audio or video.

python tools/world_tour_video.py frost-pass --music godot/art/cinder/fireflight.ogg
Use --silent-fx for music-only trailers. Requires NumPy, ffmpeg and ffprobe.
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np

REPO = Path(__file__).resolve().parents[1]
RENDERS = REPO / "artifacts/grand-prix/world-tour/renders"
FPS = 30
HZ = 48000
TICK = HZ // 60
FLAGS = 0x08004000 if os.name == "nt" else 0  # Hidden, below-normal priority.
FFMPEG = ["ffmpeg", "-hide_banner", "-v", "error", "-nostdin", "-xerror",
          "-filter_threads", "1", "-filter_complex_threads", "1", "-threads", "2"]


def match_capture(log, count):
    markers = re.findall(r"^PASS\b.*?\b(?:frames|shots)=(\d+)\b", log, re.M)
    if not markers or int(markers[-1]) != count or re.search(
        r"ERROR:|FAILED|FATAL:|recoveries=[1-9]", log
    ):
        raise ValueError(f"Expected a successful capture log matching {count} frames")


def check_source(root, silent_fx):
    images = list(root.glob("flight-*.jpg"))
    count = len(images)
    if not count or any(not (root / f"flight-{i:04d}.jpg").is_file() for i in range(count)):
        raise ValueError("Need contiguous flight-0000.jpg … flight-NNNN.jpg")
    log = root / "movie.log"
    if silent_fx and not log.is_file():
        logs = list(root.glob("*.log"))
        if len(logs) == 1:
            log = logs[0]
    match_capture(log.read_text(encoding="utf-8-sig"), count)
    return count


def read_pcm(root, name):
    path = root / (name + ".pcm")
    if not path.stat().st_size or path.stat().st_size % 2:
        raise ValueError(f"Invalid 16 kHz mono PCM stream {name}")
    return np.fromfile(path, dtype="<i2").astype(np.float32) / 32768


def mix_fx(root, count):
    """Read a clocked stereo take or re-mix a historic mono capture."""
    path = root / "fx-stereo.f32"
    if path.is_file():
        ticks = count*2
        if path.stat().st_size != ticks*TICK*2*4:
            raise ValueError("Soundtrack does not match the length of the video")
        values = np.fromfile(path, dtype="<f4").reshape(-1, 2)
        if not np.isfinite(values).all() or not np.any(values):
            raise ValueError("Empty or non-finite output from the game")
        rows = (root/"fx-events.txt").read_text(encoding="utf-8").splitlines()
        if len(rows) != ticks:
            raise ValueError("Missing 60 Hz sound events")
        events = Counter(name for row in rows for name in row.split(",") if name)
        if any(not re.fullmatch("[a-z_]{1,24}", name) for name in events):
            raise ValueError("Invalid event name")
        return values, dict(events)

    # Older captures saved mono 16 kHz cues and wind levels.
    rows = [row.split("\t") for row in (root / "fx.tsv").read_text(encoding="utf-8-sig").splitlines()]
    if len(rows) != count * 2 or any(len(row) != 3 for row in rows):
        raise ValueError("Expected two gain, pitch and cue rows per image")
    levels = np.array([row[:2] for row in rows], dtype=float)
    if (not np.isfinite(levels).all() or levels[:, 0].min() < 0 or levels[:, 0].max() > 1
            or levels[:, 1].min() <= 0 or levels[:, 1].max() > 8):
        raise ValueError("Invalid wind gain or pitch")
    out = np.zeros(len(rows) * TICK, dtype="<f4")
    if levels[:, 0].max() > 0:
        wind = read_pcm(root, "wind")
        loop = np.r_[wind, wind[0]]
        positions = np.arange(len(loop))
        phase = 0.
        frac = np.arange(TICK) / TICK
        for tick, (gain, pitch) in enumerate(levels):
            g2, p2 = levels[min(tick + 1, len(rows) - 1)]
            if not gain and not g2:
                phase = 0.
                continue
            sample = phase + np.cumsum((pitch + (p2 - pitch) * frac) / 3)
            phase = sample[-1] % len(wind)
            air = np.interp(sample % len(wind), positions, loop)
            out[tick*TICK:(tick+1)*TICK] = .78 * (gain + (g2 - gain) * frac) * air

    clips = {}
    events = Counter()
    for tick, (_, _, marks) in enumerate(rows):
        for name in filter(None, marks.split(",")):
            if name not in ("count", "go", "boost", "lap", "finish"):
                raise ValueError(f"Unknown cue at tick {tick}")
            if name not in clips:
                pcm = read_pcm(root, name)
                clips[name] = .365 * np.interp(np.arange(len(pcm)*3) / 3, np.arange(len(pcm)), pcm)
            at = tick * TICK
            cue = clips[name][:len(out)-at]
            out[at:at+len(cue)] += cue
            events[name] += 1
    if not np.any(out):
        raise ValueError("No audible effects recorded. Use --silent-fx for a music-only reel")
    return out, dict(events)


def encode(root, music, output, count, fx):
    # Limit the audio by sample count only. -t or -shortest can drop the last JPEG.
    n = count * (HZ // FPS)
    fade = min(3*HZ, n//4)
    cmd = FFMPEG + ["-framerate", str(FPS), "-start_number", "0", "-i", str(root / "flight-%04d.jpg"),
                    "-stream_loop", "-1", "-i", str(music)]
    stereo = fx is not None and fx.ndim == 2
    # Start the same background recording with the countdown after the
    # 75-frame establishing shot. Original mono projects keep their levels.
    music_start = "volume=-16dB,adelay=2500:all=1" if stereo else "volume=-5dB"
    audio = (f"[1:a]aresample={HZ},aformat=channel_layouts=stereo,atrim=end_sample={n},asetpts=N/SR/TB,"
             f"{music_start},afade=t=in:ns={min(HZ//4,fade)},afade=t=out:ss={n-fade}:ns={fade}")
    if fx is not None:
        cmd += ["-f", "f32le", "-ar", str(HZ), "-ac", "2" if stereo else "1", "-i", "pipe:0"]
        tail = min(HZ//2 if stereo else HZ//24, fade)
        route = "" if stereo else ",pan=stereo|c0=c0|c1=c0"
        audio += (f"[music];[2:a]afade=t=out:ss={n-tail}:ns={tail}{route}[fx];"
                  "[music][fx]amix=inputs=2:duration=first:normalize=0")
    if stereo:
        audio += ",volume=4dB"
    audio += f",alimiter=limit=0.85:level=0:latency=1,apad=whole_len={n},atrim=end_sample={n}[mix]"
    cmd += ["-filter_complex", audio, "-map", "0:v:0", "-map", "[mix]",
            "-vf", "scale=in_range=full:out_range=limited,format=yuv420p", "-c:v", "libx264",
            "-threads:v", "3", "-preset", "veryfast", "-crf", "18", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(HZ), "-ac", "2", str(output)]
    subprocess.run(cmd, input=None if fx is None else fx.tobytes(), creationflags=FLAGS, check=True)


def longest_run(flags):
    breaks = np.flatnonzero(~np.r_[False, flags, False])
    return int(np.max(np.diff(breaks)) - 1)


def frame_metrics(avg, contrast, change):
    blank = longest_run((avg < 9) | (avg > 249) | (contrast < 3))
    still = longest_run(change < .04)
    if blank >= 3 or still >= FPS // 2:
        raise ValueError(f"Found blank or frozen frames (longest spans {blank} blank, {still} still)")
    return {"minimum_mean_luma": float(avg.min()), "minimum_contrast_sd": float(contrast.min()),
            "median_frame_change": float(np.median(change)) if change.size else 0.,
            "unchanged_pairs": int((change == 0).sum()), "longest_still_pairs": still,
            "longest_blank_frames": blank, "max_delta_frames": (np.argsort(change)[-5:] + 1).tolist()}


def audio_metrics(peak, powers):
    quiet = powers < 1.e-8
    if not .005 < peak < 1 or not np.isfinite(powers).all() or quiet.all() or quiet[1:-1].any():
        raise ValueError(f"Audio has silence, clipping or invalid levels (peak {peak})")
    return {"peak_dbfs": float(20*np.log10(peak)), "silent_half_seconds": int(quiet.sum())}


def decode(path, options, size):
    cmd = FFMPEG + ["-i", str(path), *options, "pipe:1"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, creationflags=FLAGS) as proc:
        while data := proc.stdout.read(size):
            yield data
        if proc.wait():
            raise RuntimeError("ffmpeg failed while verifying the movie")


def validate(path, count):
    fields = "stream=codec_type,codec_name,width,height,duration,r_frame_rate,nb_frames,sample_rate,channels"
    metadata = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", fields, "-of",
                                        "json", str(path)], creationflags=FLAGS)
    video, audio = json.loads(metadata)["streams"]
    if (video["codec_name"] != "h264" or int(video["nb_frames"]) != count
            or video["width"] * 9 != video["height"] * 16 or video["r_frame_rate"] != f"{FPS}/1"
            or audio["codec_name"] != "aac" or audio["channels"] != 2 or int(audio["sample_rate"]) != HZ
            or any(abs(float(s["duration"])-count/FPS) >= 1/FPS for s in (audio, video))):
        raise ValueError("Unexpected video/audio formats, durations or frame count")

    # Keep memory bounded even when verifying a full tour. Decode every image.
    avg, contrast, change = [], [], []
    previous = None
    filters = ["-an", "-vf", "scale=160:90:flags=area,format=gray", "-f", "rawvideo"]
    for chunk in decode(path, filters, 64*160*90):
        gray = np.frombuffer(chunk, dtype=np.uint8).reshape(-1, 90*160).astype(np.int16)
        avg.extend(gray.mean(axis=1))
        contrast.extend(gray.std(axis=1))
        if previous is not None:
            change.append(np.abs(gray[0] - previous).mean())
        change.extend(np.abs(np.diff(gray, axis=0)).mean(axis=1))
        previous = gray[-1].copy()
    if len(avg) != count:
        raise ValueError(f"Decoded {len(avg)} of {count} frames")
    frames = frame_metrics(np.asarray(avg), np.asarray(contrast), np.asarray(change))

    peak = 0.
    powers = []
    decoded = 0
    expected = count * (HZ // FPS)
    for chunk in decode(path, ["-vn", "-f", "f32le"], HZ//2 * 2 * 4):
        pcm = np.frombuffer(chunk, dtype="<f4").reshape(-1, 2)
        signal = pcm[:max(0, expected-decoded)]
        if signal.size:
            peak = max(peak, float(np.abs(signal).max()))
            powers.append(float(np.square(signal).mean()))
        decoded += len(pcm)
    if abs(decoded - expected) > 1024:  # up to one AAC packet of padding
        raise ValueError(f"Decoded {decoded} samples, expected {expected}")
    return {"streams": [video, audio], **frames, **audio_metrics(peak, np.asarray(powers))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("label")
    p.add_argument("--music", required=True, type=Path)
    p.add_argument("--silent-fx", action="store_true", help="Use music only, no recorded game effects needed")
    args = p.parse_args()
    root = RENDERS / args.label
    if (not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,79}", args.label)
            or root.resolve() != root or not root.is_dir()):
        p.error("Expected an existing render label")
    music = (REPO / args.music).resolve()
    if not music.is_relative_to(REPO) or not music.is_file() or music.suffix.lower() != ".ogg":
        p.error("Expected a local .ogg soundtrack inside the project")
    count = check_source(root, args.silent_fx)
    fx, events = (None, {}) if args.silent_fx else mix_fx(root, count)
    print(f"Encoding {count} frames with {music.name} and {sum(events.values())} cues", flush=True)
    with TemporaryDirectory(dir=root) as temp:
        movie = Path(temp) / "race.mp4"
        report = Path(temp) / "movie-check.json"
        encode(root, music, movie, count, fx)
        result = validate(movie, count)
        result.update(music=music.relative_to(REPO).as_posix(), cues=events, frames=count)
        report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        movie.replace(root / movie.name)
        report.replace(root / report.name)
    print(f"PASS {args.label} {count} frames {count/FPS:.3f}s peak {result['peak_dbfs']:.2f} dBFS")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
