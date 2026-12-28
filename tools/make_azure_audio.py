"""Synthesize original 48 kHz stereo 16-bit PCM WAV clips for Starlight Azure Dragon.

Generates without external samples or playback devices:
  - godot/art/flight/call_azure.wav  (~1.50 s, wardrobe preview call)
  - godot/art/flight/azure_a.wav     (~0.56 s, downstroke cloud-fin whoosh A)
  - godot/art/flight/azure_b.wav     (~0.62 s, downstroke cloud-fin whoosh B)

Uses FFmpeg ebur128 measurement to normalize each clip to match the existing
World Tour guardian audio loudness and peak envelopes.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "godot/art/flight"
SR = 48000
TAU = 2.0 * np.pi
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / max(1e-9, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def fft_bandpass(sig: np.ndarray, lo_hz: float, hi_hz: float, order: float = 2.0) -> np.ndarray:
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(len(sig), 1.0 / SR)
    hp = 1.0 / (1.0 + (lo_hz / np.maximum(freqs, 1.0)) ** (2.0 * order))
    lp = 1.0 / (1.0 + (freqs / max(hi_hz, 1.0)) ** (2.0 * order))
    hp[0] = 0.0
    return np.fft.irfft(spec * hp * lp, n=len(sig)).astype(np.float32)


def synth_call(seed: int = 2901) -> np.ndarray:
    """Celestial azure dragon call: warm resonant rising-blooming trill + subtle jade chime."""
    rng = np.random.default_rng(seed)
    dur = 1.50
    n = round(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR

    # Pitch contour: gentle low breathy onset -> noble rising fifth -> lyrical settle with vibrato
    base_f = (
        235.0
        + 215.0 * smoothstep(0.05, 0.36, t)
        - 75.0 * smoothstep(0.46, 1.15, t)
        + 18.0 * np.sin(TAU * 6.4 * t) * smoothstep(0.18, 0.45, t) * (1.0 - smoothstep(1.05, 1.48, t))
    )
    phase = np.cumsum(TAU * base_f / SR)

    # Rich dragon vocal body (fundamental + 2nd + soft 3rd/5th formants)
    fm = 0.24 * np.sin(phase * 2.0) * smoothstep(0.04, 0.28, t) * np.exp(-t * 1.4)
    body = (
        0.58 * np.sin(phase + fm)
        + 0.34 * np.sin(2.0 * phase + 0.35 * fm)
        + 0.16 * np.sin(3.0 * phase) * np.exp(-t * 1.1)
        + 0.07 * np.sin(4.0 * phase) * np.exp(-t * 1.8)
    )
    # Warm vocal breath envelope
    env_body = smoothstep(0.015, 0.14, t) * (1.0 - smoothstep(0.68, 1.42, t))
    env_body *= 0.85 + 0.15 * np.sin(TAU * 4.5 * t)
    vocal = body * env_body

    # Airy wind-throat breath texture
    breath_raw = rng.standard_normal(n)
    breath = fft_bandpass(breath_raw, 420.0, 2600.0, order=1.8)
    breath *= smoothstep(0.01, 0.12, t) * np.exp(-t * 2.6) * 0.22

    # Subtle celestial starlight-jade harmonic shimmer (D5 -> A5 -> E6 airy bloom)
    chime_l = np.zeros(n, dtype=np.float64)
    chime_r = np.zeros(n, dtype=np.float64)
    for idx, (start, freq, amp, pan) in enumerate([
        (0.08, 587.33, 0.15, -0.25),
        (0.22, 880.00, 0.14, 0.25),
        (0.38, 1174.66, 0.10, -0.18),
        (0.54, 1318.51, 0.07, 0.22),
    ]):
        dt = np.maximum(0.0, t - start)
        active = (t >= start).astype(np.float64)
        c_env = active * smoothstep(0.0, 0.025, dt) * np.exp(-dt * (3.2 + 0.4 * idx))
        tone = (np.sin(TAU * freq * dt) + 0.25 * np.sin(TAU * freq * 2.003 * dt) * np.exp(-dt * 5.0)) * c_env * amp
        chime_l += tone * (0.5 - 0.5 * pan) * 1.4
        chime_r += tone * (0.5 + 0.5 * pan) * 1.4

    # Slight stereo widening via short Haas/reflection tap (11 ms / 19 ms)
    delay1 = round(0.011 * SR)
    delay2 = round(0.019 * SR)
    left = vocal + breath + chime_l
    right = vocal * 0.96 + np.roll(vocal, delay1) * 0.14 + np.roll(breath, delay2) * 0.95 + chime_r
    right[:delay2] = vocal[:delay2] + breath[:delay2] + chime_r[:delay2]

    # Gentle tail fade to exact zero (no click)
    fade_out = 1.0 - smoothstep(dur - 0.06, dur, t)
    stereo = np.stack([left * fade_out, right * fade_out], axis=1).astype(np.float32)
    return stereo


def synth_flap(duration: float, seed: int, pitch_shift: float = 1.0) -> np.ndarray:
    """Silky cloud-fin / wave-vane downstroke whoosh."""
    rng = np.random.default_rng(seed)
    n = round(SR * duration)
    t = np.arange(n, dtype=np.float64) / SR

    # Two-layer air displacement: deep water-silk whoosh + mid-band fin sweep
    noise_l = rng.standard_normal(n)
    noise_r = rng.standard_normal(n) * 0.45 + noise_l * 0.89

    low_l = fft_bandpass(noise_l, 55.0 * pitch_shift, 270.0 * pitch_shift, order=2.0)
    low_r = fft_bandpass(noise_r, 55.0 * pitch_shift, 270.0 * pitch_shift, order=2.0)

    mid_l = fft_bandpass(noise_l, 240.0 * pitch_shift, 980.0 * pitch_shift, order=1.8)
    mid_r = fft_bandpass(noise_r, 240.0 * pitch_shift, 980.0 * pitch_shift, order=1.8)

    # Silky airy fin-tip flutter (subtle, never harsh)
    air_l = fft_bandpass(noise_l, 950.0 * pitch_shift, 2400.0 * pitch_shift, order=2.0)
    air_r = fft_bandpass(noise_r, 950.0 * pitch_shift, 2400.0 * pitch_shift, order=2.0)

    # Low resonant fin-stroke body thump (drops smoothly from 84 Hz -> 48 Hz)
    f_thump = (84.0 - 36.0 * smoothstep(0.02, 0.24, t)) * pitch_shift
    thump = np.sin(np.cumsum(TAU * f_thump / SR)) * smoothstep(0.006, 0.055, t) * np.exp(-t * 9.5) * 0.28

    # Natural downstroke envelope: builds quickly to peak around 0.14 s, trails off softly
    env_low = smoothstep(0.008, 0.13, t) * np.exp(-np.maximum(0.0, t - 0.10) * 6.8)
    env_mid = smoothstep(0.025, 0.15, t) * np.exp(-np.maximum(0.0, t - 0.13) * 9.2)
    env_air = smoothstep(0.055, 0.18, t) * np.exp(-np.maximum(0.0, t - 0.16) * 11.5)

    fade_out = 1.0 - smoothstep(duration - 0.04, duration, t)
    left = (low_l * env_low * 1.15 + mid_l * env_mid * 0.62 + air_l * env_air * 0.16 + thump) * fade_out
    right = (low_r * env_low * 1.15 + mid_r * env_mid * 0.62 + air_r * env_air * 0.16 + thump) * fade_out
    return np.stack([left, right], axis=1).astype(np.float32)


def measure_lufs(audio: np.ndarray) -> tuple[float, float]:
    raw = np.ascontiguousarray(audio, dtype="<f4").tobytes()
    proc = subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner",
            "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0",
            "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-",
        ],
        input=raw,
        capture_output=True,
        check=True,
        creationflags=NO_WINDOW,
    )
    text = proc.stderr.decode(errors="replace").split("Summary:")[-1]
    lufs = float(re.search(r"I:\s+([-\d.]+)", text).group(1))
    peak = float(re.search(r"Peak:\s+([-\d.]+)", text).group(1))
    return lufs, peak


def write_normalized_wav(path: Path, audio: np.ndarray, target_lufs: float, max_peak_db: float) -> tuple[float, float]:
    lufs, peak = measure_lufs(audio)
    gain_db = target_lufs - lufs
    if peak + gain_db > max_peak_db:
        gain_db = max_peak_db - peak
    scaled = np.clip(audio * (10.0 ** (gain_db / 20.0)), -0.98, 0.98).astype("<f4")
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0",
            "-c:a", "pcm_s16le", str(path),
        ],
        input=np.ascontiguousarray(scaled).tobytes(),
        check=True,
        creationflags=NO_WINDOW,
    )
    # Re-measure the written WAV file directly
    proc = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
        capture_output=True,
        check=True,
        creationflags=NO_WINDOW,
    )
    summary = proc.stderr.decode(errors="replace").split("Summary:")[-1]
    final_lufs = float(re.search(r"I:\s+([-\d.]+)", summary).group(1))
    final_peak = float(re.search(r"Peak:\s+([-\d.]+)", summary).group(1))
    return final_lufs, final_peak


def main() -> None:
    specs = [
        ("call_azure.wav", synth_call(2901), -18.0, -4.0),
        ("azure_a.wav", synth_flap(0.56, 2902, 1.00), -22.5, -6.2),
        ("azure_b.wav", synth_flap(0.62, 2903, 0.94), -22.5, -6.2),
    ]
    for filename, clip, target_lufs, max_peak in specs:
        dest = OUT_DIR / filename
        lufs, peak = write_normalized_wav(dest, clip, target_lufs, max_peak)
        print(f"AUDIO {filename:15s} dur={len(clip)/SR:.2f}s I={lufs:.1f} LUFS Peak={peak:.1f} dBFS bytes={dest.stat().st_size}")


if __name__ == "__main__":
    main()
