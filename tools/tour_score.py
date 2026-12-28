"""Render an original World Tour loop with Python, NumPy and FFmpeg.

    python tools/tour_score.py frost

No samples, MIDI files, sound device or GUI. Each invocation starts a new
seeded orchestra. The bow tables, drum synthesis and noise utilities are
from the project's Fireflight score. All event times are in quarter notes.
"""
import argparse
from functools import lru_cache
from pathlib import Path
import re
import subprocess

from cinder_score import SR, TAU, color_noise, drum, rms, samples, smooth, table
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "godot/art/score"
AUDIO = ["-f", "f32le", "-ar", str(SR), "-ac", "2"]
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)


def ffmpeg(data, *args):
    return subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-threads", "1", "-filter_threads", "1", *args],
        input=memoryview(data), check=True, capture_output=True, creationflags=NO_WINDOW,
    )


def levels(data):
    result = ffmpeg(data, *AUDIO, "-i", "pipe:0", "-af",
                    "ebur128=peak=true:framelog=verbose", "-f", "null", "-")
    log = result.stderr.decode(errors="replace").split("Summary:")[-1]
    return tuple(float(re.search(rf"{key}:\s+([-\d.]+)", log)[1]) for key in ("I", "Peak"))


def export(name, audio):
    loudness, peak = levels(audio)
    audio *= 10 ** (min(-15 - loudness, -1.9 - peak) / 20)
    encoded = ffmpeg(audio, "-loglevel", "error", *AUDIO, "-i", "pipe:0", "-map_metadata", "-1",
                     "-c:a", "libvorbis", "-q:a", "5", "-flags:a", "+bitexact",
                     "-fflags", "+bitexact", "-f", "ogg", "pipe:1").stdout
    decoded = ffmpeg(encoded, "-loglevel", "error", "-i", "pipe:0", *AUDIO, "pipe:1").stdout
    decoded = np.frombuffer(decoded, dtype="<f").reshape(-1, 2)
    loudness, peak = levels(decoded)
    jump = np.max(np.abs(decoded[-1] - decoded[0]))
    floor = min(rms(decoded[i:i+SR//4]) for i in range(0, len(decoded), SR//4))
    print(f"{name}    {len(decoded)} samples    {len(decoded)/SR:.3f} s    {len(encoded)} bytes\n"
          f"{loudness:.1f} LUFS    {peak:.1f} dBTP    quietest 250 ms {20*np.log10(floor):.1f} dBFS"
          f"    seam {jump:.5f}")
    if (decoded.shape != audio.shape or not np.isfinite(decoded).all() or
            not -15.8 <= loudness <= -14.2 or peak >= -1 or floor < .005 or jump > .08):
        raise ValueError("Loop failed post-encode quality checks")
    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / f"{name}.ogg").write_bytes(encoded)


@lru_cache(None)
def mallet(key, instrument):
    # Bar overtones and independent decay rates, from felt hammers to ice.
    ratios, gains, decay = {
        "celesta": ((1, 2.003, 3.008, 5.42, 8.88), (1, .22, .086, .20, .069), 5.5),
        "glock": ((1, 1.0021, 2.75, 4.13, 6.71), (1, .37, .18, .086, .05), 2.65),
        "ice": ((1, 1.005, 1.527, 2.53, 3.92, 5.18), (1, .41, .22, .25, .09, .07), 3.2),
        "harp": ((1, 2.001, 3.005, 4.01, 5.019, 6.03), (1, .49, .29, .15, .12, .09), 6.8),
    }[instrument]
    t = samples(6.2 / decay)
    out = np.zeros_like(t)
    f = 440 * 2**((key-69) / 12)
    for ratio, gain in zip(ratios, gains, strict=True):
        if ratio*f < 16500:
            out += gain * np.cos(TAU*f*ratio*t) * np.exp(-decay*t*(.78 + .22*ratio))
    return out * smooth(t/.002) * smooth((t[-1]-t)/.036)


class Score:
    """Circular timeline with either separate stems or a low-memory live mix."""
    def __init__(self, bpm, beats, seed, live=None):
        self.beat = 60 / bpm
        self.size = round(beats * self.beat * SR)
        self.rng = np.random.default_rng(seed)
        self.live = live
        buses = ("dry", "send") if live else ("lead", "bass", "bed", "bells", "drums", "air")
        self.parts = {key: np.zeros((self.size, 2), dtype="f") for key in buses}

    def put(self, part, at, sound, level, pan=0):
        if self.live and part in self.live:
            trim, wet = self.live[part]
            self.put("dry", at, sound, level*trim, pan)
            self.put("send", at, sound, level*trim*wet, pan)
            return
        track = self.parts[part]
        start = round(at * self.beat * SR) % self.size
        n = min(self.size - start, len(sound))
        for channel, power in enumerate((1-pan, 1+pan)):
            gain = level * np.sqrt(.5 * power)
            track[start:start+n, channel] += sound[:n] * gain
            if n < len(sound):
                track[:len(sound)-n, channel] += sound[n:] * gain

    def bow(self, part, at, key, length, level, pan=0, voice="bow", players=3, short=False):
        dur = self.beat * length
        attack, release, depth = {
            "bow": (.068, .16, .0055), "bass": (.015, .09, .0005),
            "choir": (.2, .32, .003), "brass": (.06, .17, .0035),
        }[voice]
        if short:
            attack, release = .014, .07
        t = samples(dur + release)
        env = smooth(t/attack) * smooth((t[-1]-t)/release)
        if short:
            env *= np.exp(-7.3*t)
        else:
            env *= 1 - .1*np.cos(t*TAU/(dur+.04))
        wave = table(voice, key)
        for i in range(players):
            seat = (2*i + 1)/players - 1
            freq = 440 * 2**((key-69) / 12) * (1 + seat*.007 + self.rng.normal(0, .0006))
            speed = TAU*self.rng.uniform(4.8, 5.9)
            bend = depth * np.sin(t*speed + self.rng.uniform(0, TAU)) * smooth(t/.29) / speed
            phase = freq * (t + bend + .00043*np.exp(-29*t))
            x = ((phase + self.rng.random()) % 1) * 2048
            index = x.astype(np.int32)
            tone = wave[index] + (x-index)*(wave[index+1]-wave[index])
            delay = (self.rng.normal(0, .005) + .012*seat - attack*.43)/self.beat
            self.put(part, at + delay, tone*env, level/np.sqrt(players), pan + .53*seat)

    def ring(self, at, key, level, pan, instrument="celesta", part="bells"):
        self.put(part, at+self.rng.normal(0, .008), mallet(key, instrument), level, pan)

    def hit(self, at, key, level, pan=0):
        sound = drum(key, int(self.rng.integers(-2, 3)))
        self.put("drums", at+self.rng.normal(0, .009), sound, level*self.rng.uniform(.94, 1.05), pan)

    def shimmer(self, at, length, level, pan, reverse=False):
        t = samples(length * self.beat)
        noise = color_noise(t, [(0, 0), (1100, .05), (4800, .7), (8700, 1), (15200, 0)])
        noise *= smooth(t/.004) * np.exp(-5.8*t/t[-1]) * smooth((t[-1]-t)/.01)
        self.put("drums", at, noise[::-1] if reverse else noise, level, pan)

    def hall(self, mix, send):
        # Convolve in blocks; the final, possibly partial block rings into bar one.
        block = SR * 2
        t = samples(2)
        for ch in range(2):
            ir = color_noise(t, [(0, 0), (170, .1), (620, 1), (4600, .65), (11900, 0)])
            ir *= smooth((t-.025)/.06) * np.exp(-3.5*t)
            ir *= .3 / np.linalg.norm(ir)
            for delay, gain in ((.023, .21), (.047, -.14), (.09, .16), (self.beat*.75, .14),
                                (self.beat*1.5, .077)):
                ir[round(SR*(delay + self.rng.uniform(-.004, .004)))] += gain
            room = np.fft.rfft(ir, 2*block)
            for i in range(0, self.size, block):
                dry = send[i:i+block, ch]
                wet = np.fft.irfft(np.fft.rfft(dry, 2*block)*room)
                n = min(len(wet), self.size-i)
                mix[i:i+n, ch] += wet[:n]
                mix[:len(wet)-n, ch] += wet[n:]

    def mix(self, levels=None, dynamics=()):
        if self.live:
            mix, send = self.parts.pop("dry"), self.parts.pop("send")
        else:
            mix, send = (np.zeros_like(self.parts["lead"]) for _ in range(2))
            for stem, (db, wet) in levels.items():
                sig = self.parts[stem]
                sig *= 10**(db/20)/rms(sig)
                mix += sig
                send += sig*wet
        self.hall(mix, send)
        del send
        # Conduct the full mix through the scene changes. Match both loop
        # endpoints and use flat tangents to avoid a gain kink on repeat.
        assert dynamics[0] == (0, dynamics[-1][1])
        assert round(dynamics[-1][0] * self.beat * SR) == self.size
        for (a, db), (b, end_db) in zip(dynamics, dynamics[1:]):
            i, j = round(a*self.beat*SR), round(b*self.beat*SR)
            fade = smooth(np.arange(j-i, dtype="f")/(j-i))
            mix[i:j] *= (10**((db + fade*(end_db-db))/20))[:, None]
        side = .15*(mix[:, 0]-mix[:, 1])
        mix[:, 0] += side
        mix[:, 1] -= side
        mix -= mix.mean(axis=0)
        mix *= .15/rms(mix)
        return .82 * np.tanh(mix/.82)


def frost():
    """Sunrise Carillon · D major · 56 bars, 144 bpm."""
    s = Score(144, 56*4, 10517)
    # Bass and five voices, with suspended and first-inversion alternates.
    chords = {
        "D": (38, 50, 54, 57, 62, 66),
        "i": (42, 50, 57, 62, 66, 69),
        "G": (31, 50, 55, 59, 62, 69),
        "b": (35, 47, 54, 57, 62, 66),
        "A": (33, 52, 57, 61, 64, 69),
        "s": (33, 52, 55, 57, 62, 64),
        "e": (40, 47, 52, 55, 59, 64),
        "f": (42, 49, 54, 57, 61, 69),
        "F": (42, 49, 58, 61, 64, 66),
    }
    # One bar per phrase, durations in eighths. Uppercase starts at D4;
    # F and C are sharp, H is A# leading back to B minor in the cave.
    pitches = dict(zip("DEFGABCHdefgabc_", [62,64,66,67,69,71,73,70,74,76,78,79,81,83,85,None]))
    sections = [
        # A four-note chime beyond the arches.
        ("DGbA", .78, [
            "A2d3e1f2", "e2d2B3A1", "F2A2d2f2", "e3C1A2_2"]),
        # Flags and the palace.
        ("DiGAbfGA", .88, [
            "A2d3e1f2", "e2d2A3F1", "G2B1d2A1B2", "C4A2E2",
            "F2B3C1d2", "C2A2F3A1", "B3A1G2B2", "A4_1A1B1C1"]),
        ("DeGAbAiG", .96, [
            "d3A1d2f2", "e2B1G1B2e2", "d3B1A2G2", "E3A1C3e1",
            "f3e1d2B2", "e2C2A3C1", "d4A2F2", "G3A1B2d2"]),
        # Skimming the ice; a darker answer, then the third arch.
        ("efbDGieF", .85, [
            "e3B1G2B2", "A1C1e2C3A1", "F2d2B3A1", "F4E2D2",
            "G2B3d1e2", "f3e1d2A2", "G2B2e3d1", "C4H2F2"]),
        # Blue chamber. The same intervals are passed from glass to voice.
        ("bDAfGDes", .48, [
            "B2d3e1f2", "A4F2D2", "_2A2C2e2", "C3A1F4",
            "G3A1B2d2", "A4_2F2", "G2B2e2d2", "A4_1E1G1A1"]),
        # Spiral climb, carried by triplet figures and tolling bells.
        ("GAbfGAbA", .95, [
            "B3d1G2A2", "C3e1A2B2", "d3f1B2d2", "C2e2f3e1",
            "d2B2d2g2", "e3C1e2a2", "f3e1d2f2", "e4C2A2"]),
        # Above the bridge. Reprise with descant and octave violins.
        ("DiGAbGeA", 1.04, [
            "A2d3e1f2", "e2d2A2d2", "g3f1e2d2", "e4C2A2",
            "F2B3C1d2", "g3f1d2B2", "G2B1d1e2g2", "a4e3C1"]),
        ("DGeA", .83, [
            "d5A1F2", "G2B3A1G2", "E3G1B2e2", "C3A1_2E1F1"]),
    ]
    bar = 0
    for harmony, strength, melody in sections:
        for i, (chord, phrase) in enumerate(zip(harmony, melody, strict=True)):
            t = bar*4
            notes = chords[chord]
            cave = 28 <= bar < 36
            tower = 36 <= bar < 44
            finale = 44 <= bar < 52
            push = strength * (1 + .04*(i%4) + .12*(cave and i > 3))
            # Sustained, widely seated string sections over a warm bass note.
            for k, pan in enumerate((-.23, .27, -.27, .3), 1):
                s.bow("bed", t, notes[k], 3.85, (.68 + .3*push)*(1-.09*k), pan)
            if cave or tower or finale:
                for k in (3, 4, 5):
                    s.bow("bed", t, notes[k], 3.97, .47 if cave else .24, (k-4)*.23, "choir")
            s.bow("bass", t, notes[0], 3.86, .52+.23*push, 0, "bass", 1)
            for step in ((0, 2.5) if cave else (0, .5, 1.5, 2, 2.75, 3.5)):
                key = notes[0]+12 if step in (0, 1.5, 2) else notes[1+(i%2)]
                s.bow("bass", t+step, key, .3, push*(1 if step in (0, 2) else .65),
                      .24 if step == int(step) else -.22, "bow", 2, True)
            # Running celesta. The rising figure moves into triplets on the climb.
            figures = ((2,3,4,3,5,4,3,4), (3,4,5,4,2,3,4,3), (2,4,3,5,4,3,2,1))
            run = (1,2,3,2,3,4,3,4,5,4,3,2) if tower else figures[bar%3]
            for j, k in enumerate(run):
                if cave and j%2:
                    continue
                moment = t + j*4/len(run)
                s.ring(moment, notes[k]+12, push*(.48 if j%3 == 0 else .34),
                       (-.52, .24, -.33, .56)[j%4])
                if j in (1, 3, 6) or cave:
                    s.ring(moment+.25, notes[k], .5, -.34, "harp")
            if tower or i == 0:
                s.ring(t, notes[4], .59, -.47, "glock")
                s.ring(t+.04, notes[4]+12, .28, .62, "glock")
            offset = 0
            for letter, count in zip(phrase[::2], phrase[1::2], strict=True):
                key, length = pitches[letter], int(count)/2
                at = t + offset
                if key is not None:
                    level = (.88 + .19*push) * (1 if length >= 1 else .82)
                    if cave or bar < 4:
                        s.ring(at, key+12, .8, .13, "glock", "lead")
                        s.bow("lead", at, key, length-.03, level*.68, -.1, "choir")
                    if not cave or i >= 5:
                        s.bow("lead", at, key, length-.09, level, .03, players=5)
                        s.bow("lead", at, key-12, length-.11, level*.42, -.17, players=2)
                    if tower or finale:
                        s.bow("lead", at, key+12, length-.12, level*.32, .18, players=3)
                    if offset == 0 and not cave:
                        s.ring(at, key+12, .34, -.31, "glock")
                offset += length
            assert offset == 4
            if finale:
                # Countermelody in the lower strings.
                for beat, note in enumerate(("FA","Dd","BG","AE","Fd","GA","BG","CE")[i]):
                    s.bow("lead", t+beat*2, pitches[note], 1.88, .43, -.27)
            # Sixteenth-note tom fills answer the straight backbeat.
            if not cave or i >= 4:
                kicks = ((0, 1.5, 2.5), (0, .75, 2, 3.5), (0, 1.5, 2, 2.75), (0, 1.5, 2))
                for beat in kicks[i%4]:
                    s.hit(t+beat, 0, push*(1.09 if not beat else .78))
                for beat in (1, 3):
                    s.hit(t+beat-.035, 1, .56*push, -.24)
                    s.hit(t+beat, 3, .57*push, .22)
                    s.shimmer(t+beat, .38, .119*push, .13)
                for j in range(8):
                    s.shimmer(t+j*.5, .39 if j%2 else .21,
                              (.063 if j%2 else .036)*push, .52 if j%2 else -.51)
                if i%4 == 3:
                    for j, kind in enumerate((2, 3, 2, 1, 1, 0)):
                        s.hit(t+2.5+j*.25, kind, push*(.36+.05*j), .44-.16*j)
            elif i%2 == 0:
                s.hit(t, 0, .55)
            if i == 0:
                for pan in (-.6, .6):
                    s.shimmer(t-2, 2, .16, pan, True)
                    s.shimmer(t, 4.6, .17*push, pan)
            bar += 1
    assert bar == 56
    # Crosswinds whisk ice shards past alternate ears, including the loop point.
    for i, start in enumerate((-4, 19, 43, 69, 91, 111, 127, 144, 166, 195, 209)):
        pan = -.8 if i%2 else .8
        t = samples(s.beat * s.rng.uniform(10, 17))
        wind = color_noise(t, [(0, 0), (175, .07), (450, 1), (960, .5), (3200, .12), (7300, 0)])
        wind *= np.sin(np.pi*t/t[-1])**2 * (.76 + .24*np.cos(5.8*t))
        s.put("air", start, wind, 1, pan)
        for j in range(5):
            s.ring(start+5+s.rng.uniform(0, 2), (81, 86, 90, 93, 98)[j],
                   .35 + .12*j, pan*(1-.5*j), "ice", "air")
    return s.mix({"lead": (-20, .81), "bass": (-21.3, .17), "bed": (-23, 1.11),
                  "drums": (-21.7, .34), "bells": (-27.5, .88), "air": (-44, .65)},
                 [(0, -1.1), (16, -.1), (40, -.7), (60, .75), (80, -.3),
                  (101, .65), (112, -3.3), (122, -3.6), (136, -1.6), (144, .4),
                  (164, -.2), (176, 1.15), (189, .1), (203, 1.2), (220, -.6), (224, -1.1)])


@lru_cache(None)
def lyre(key):
    """Two slightly detuned wire strings, picked close to the bridge."""
    f = 440 * 2**((key-69)/12)
    t = samples(1.28)
    phase = TAU*f*(t-.00027*np.exp(-46*t))
    tone = np.zeros_like(t)
    for n in range(1, 15):
        a = np.sin(n*.7) * np.sin(n*1.31) / n**1.3
        angle = phase * n*(1+.000063*n*n)
        tone += a * (np.sin(angle) + .67*np.sin(angle*1.003)) * np.exp(-t*(3.75+.89*n))
    return tone * smooth(t/.0016) * smooth((t[-1]-t)/.04)


def fjord():
    """Oars Beneath the Lights · D Dorian · 84 bars in 6/8 at dotted quarter = 112."""
    s = Score(168, 84*3, 17993)
    # Open bass fifths with four strings above the keel.
    chords = {
        "d": (38,45,50,57,62,65), "C": (36,43,48,55,60,64),
        "F": (41,48,53,57,60,65), "G": (31,38,50,55,59,62),
        "e": (40,47,52,55,59,64), "a": (33,40,48,52,57,60),
        "s": (33,40,50,52,57,62), "A": (33,40,49,52,57,61),
    }
    # The call begins low on D. A lifted B leads to the return shout.
    notes = dict(zip("LCDEFGABcXdefga_", [57,60,62,64,65,67,69,71,72,73,74,76,77,79,81,None]))
    parts = [
        ("dsdA", ["D3A3","G2E1D3","D2F1A2d1","X3A2G1"]),
        # Out of the harbour: horn and fiddle, in question and response.
        ("ddCGdFCd", ["D2D1A2G1","F3D2E1","G2E1C2E1","G2A1B3",
                      "A2D1F2G1","A3c2A1","G2E1C2E1","D5_1"]),
        ("ddCGdFCA", ["D2D1A2G1","A2c1d3","c2G1E2G1","B3G2E1",
                      "F2D1F2A1","c3A2F1","E2G1c2G1","A4_1A1"]),
        # A second crew enters over the open water.
        ("FCGdFCGA", ["c3A2F1","G2E1C3","D2G1B2c1","d3A3",
                      "A2c1f2e1","c2G1E2G1","B2A1G2E1","X3A2G1"]),
        ("dCGdeGsA", ["F2A1d2A1","G2E1G2c1","B2d1g2e1","d3A3",
                      "B2G1E2G1","D2G1B3","A2d1e2d1","X4A2"]),
        # At 38.57 s the hands lift from the drum skins. A solo voice
        # crosses twenty bars of green light over an undulating lyre.
        ("FCGdeCGa", ["A4c2","G3E3","B4d2","A5_1",
                      "E2G1B3","c2G1E3","D2G1B3","A4E2"]),
        ("FeGdFCGe", ["F3A3","G2B1e3","d3B3","A3D3",
                      "A2c1f3","e3G3","B2d1g3","e5_1"]),
        ("dGsA", ["d2A1F2A1","G2D1B3","A2d1A2E1","X3A2G1"]),
        # Pier approach at 60 s. The high answer now overlaps the call.
        ("ddCGdFCd", ["D2D1A2G1","F3A2d1","c2G1E2G1","B2G1D2E1",
                      "F2A1d2e1","f3c2A1","G2c1e2c1","d5A1"]),
        ("FCGdFCGA", ["c3A2F1","G2E1C3","D2G1B2c1","d2A1d2e1",
                      "f2e1c2A1","e2c1G3","B2d1g2d1","X4_1A1"]),
        ("dCGdeGdC", ["d2A1F2D1","G2E1G2c1","B2G1D2G1","A3d3",
                      "e2B1G2B1","d3B3","A2D1F2A1","c4G2"]),
        ("FGsA", ["A2F1C2F1","G2B1d2B1","A3D2E1","E3_1L2"]),
    ]

    def pick(at, key, level, pan):
        s.put("bells", at+s.rng.normal(0, .009), lyre(key), level, pan)

    # A dry, hollow timber knock, kept separate from the frame drums.
    tap = samples(.138)
    oak = sum(np.sin(TAU*f*tap)*a for f, a in ((625,1), (1129,.56), (1937,.33), (3083,.21)))
    oak *= smooth(tap/.0012) * np.exp(-54*tap) * smooth((tap[-1]-tap)/.012)
    bar = 0
    for harmony, phrases in parts:
        for i, (symbol, phrase) in enumerate(zip(harmony, phrases, strict=True)):
            t = bar*3
            chord = chords[symbol]
            lights = 36 <= bar < 56
            response = (bar//4)%2 == 0
            final = bar >= 56
            rev = .48 if lights else (1.06 if final else .9)
            # A rocking open fifth, with the occasional walking pickup.
            s.bow("bass", t, chord[0], 2.88, .67, 0, "bass", 1)
            for beat, key in ((0, chord[0]+12), (1.5, chord[1]+12)):
                s.bow("bass", t+beat, key, .9, rev, -.13, players=2, short=True)
            if i%2 or final:
                s.bow("bass", t+2.5, chord[2], .32, .67*rev, .16, players=2, short=True)
            for k in (1, 3, 4):
                s.bow("bed", t, chord[k], 2.9, .64 if lights else .5,
                      (k-2)*.16, "choir" if lights and k>1 else "bow")
            # Down-strokes rake three courses, up-strokes catch just two.
            for j in range(6):
                at = t+.5*j
                if lights:
                    k = ((2,3,4,5,4,3) if i%2 else (5,4,3,2,3,4))[j]
                    pick(at, chord[k]+12, .7, (-.57,.44)[j%2])
                    if j in (0, 2, 4):
                        s.ring(at+.25, chord[k]+24, .19 if j else .31,
                               .72-.28*j, "glock")
                elif j in (0, 3):
                    for k in range(3):
                        pick(at+.029*k, chord[k+2+(j==3)], .73-.12*k, -.55+.2*k)
                elif j in (2, 5):
                    for k in (5, 4):
                        pick(at+.027*(5-k), chord[k]+(12 if i%2 else 0), .43, .47)
                elif i%2 == 0 or final:
                    pick(at, chord[4+(j==4)], .32, .58)
            # Horn calls, fiddled replies and a lower antiphonal chorus.
            offset = 0
            for letter, count in zip(phrase[::2], phrase[1::2], strict=True):
                key, length = notes[letter], int(count)/2
                at = t+offset
                if key is not None:
                    if lights:
                        s.bow("lead", at, key, length-.07, .85, .16, "choir", 4)
                        s.bow("lead", at, key+12, length-.07, .44, -.14, "bow", 2)
                    else:
                        voice = "bow" if response and bar >= 4 else "brass"
                        s.bow("lead", at, key, length-.1, .98, -.08, voice, 3)
                        if response and length >= 1 and offset == 0:
                            s.bow("lead", at-.17, key-2, .14, .41, .17, players=1, short=True)
                        if not response or final:
                            s.bow("lead", at, key-12, length-.07, .7, .12, "choir", 3)
                        if final or 20 <= bar < 32:
                            s.bow("lead", at, key+12, length-.14, .33, .22, players=2)
                offset += length
            assert offset == 3
            if final or 20 <= bar < 36:
                s.bow("bed", t, chord[5], 1.3, .62, .21, "brass", 2)
                s.bow("bed", t+1.5, chord[4], 1.23, .47, -.24, "brass", 2)
            # Hands strike together on the pull; a second drummer flams on
            # the return, occasionally crossing the pulse with three duplets.
            if not lights or bar >= 48:
                s.hit(t, 0, rev)
                s.hit(t+.029, 2, .46*rev, -.38)
                s.hit(t+1.47, 1, .68*rev, .22)
                s.hit(t+1.51, 3, .53*rev, -.28)
                for beat in ((1, 2, 2.5) if i%2 else (.5, 1, 2.5)):
                    s.hit(t+beat, 2 if beat == 1 else 1, .38*rev, .52 if beat == 1 else -.43)
                for beat in ((0, 1, 2) if i == 6 else (1, 2.5)):
                    s.put("drums", t+beat, oak, .31*rev, .34)
                if i%4 == 3:
                    for j, key in enumerate((2, 3, 2, 1, 0)):
                        s.hit(t+1.75+j*.25, key, (.33+.07*j)*rev, -.56+.27*j)
                if final or i%2:
                    for j in range(6):
                        s.shimmer(t+j*.5, .22, .047*rev, .48 if j%2 else -.47)
            elif i%2 == 0:
                s.hit(t, 0, .47)
            if bar in (4, 20, 36, 44, 56, 72, 80):
                s.shimmer(t-3, 3, .17, -.64, True)
                s.shimmer(t, 4.4, .18, .61)
            bar += 1
    assert bar == 84
    # Asymmetrical surf: a swell of low water with a delayed curl of foam.
    # The ebb of the last wave wraps right across the first downbeat.
    for j in range(32):
        at = 252*j/32 + s.rng.uniform(-.9,.9)
        pan = (-.78, .34, -.29, .81)[j%4]
        w = samples(s.beat*s.rng.uniform(9, 12))
        swell = color_noise(w, [(0,0), (63,.04), (230,1), (460,.55), (1720,.1), (4300,0)])
        swell *= np.sin(np.pi*w/w[-1])**2
        s.put("air", at, swell, 1.1, pan)
        foam = color_noise(w, [(0,0), (530,.05), (1620,.41), (5100,1), (10600,.21), (15000,0)])
        foam *= smooth(w/.36)*np.exp(-w*1.6)*smooth((w[-1]-w)/.09)
        s.put("air", at+4, foam, s.rng.uniform(.39,.77), pan*.5)
    return s.mix({"lead": (-19.6, .7), "bass": (-21.8, .18), "bed": (-23.9, .93),
                  "drums": (-20.9, .29), "bells": (-24.1, .69), "air": (-41, .48)},
                 [(0, -.7), (12, .2), (32, -.8), (57, .14), (60, .9), (96, .7),
                  (108, -2.4), (124, -3.4), (140, -2.65), (156, -1.1), (168, .84),
                  (184, .25), (202, 1.1), (222, .33), (236, 1), (252, -.7)])


def wood_flute(score, at, key, length, level, pan):
    """A breathy attack into a soft, slightly bent open-pipe tone."""
    f = 440 * 2**((key-69)/12)
    t = samples(length*score.beat+.074)
    breath = color_noise(t, [(0,0), (420,.04), (f*2.7,1), (f*4.1,.53), (7300,.22), (13000,0)])
    pulse = TAU*score.rng.uniform(4.7,5.7)
    flutter = np.sin(pulse*t + score.rng.uniform(0,TAU)) * smooth(t/.19)
    phase = TAU*f*(t+.00091*np.exp(-37*t)+.0042*flutter/pulse)
    body = np.sin(phase) + .28*np.sin(2*phase) + .102*np.sin(3*phase) + .047*np.sin(5*phase)
    tone = body * smooth(t/.045) * (.93 + .07*flutter)
    tone += breath * (.037 + .17*np.exp(-t*37))
    tone *= smooth(t/.008)*smooth((t[-1]-t)/.091)
    score.put("lead", at-.041, tone, level, pan)


def creek(score):
    # Small overlapping tongues of water and individual bubbling transients.
    for j in range(48):
        at = 4*j - 2
        t = samples(score.beat*6)
        stream = color_noise(t, [(0,0), (150,.1), (570,.73), (1480,1), (3800,.5), (8600,.09), (14700,0)])
        stream *= np.sin(np.pi*t/t[-1])**2 * (.83 + .17*np.cos(9.4*t))
        gain = 1 if j < 9 or j >= 35 else .38
        score.put("air", at, stream, .76*gain, .68 if j%2 else -.65)
        for _ in range(11):
            w = samples(score.rng.uniform(.055,.13))
            f = score.rng.uniform(430,1820)
            drop = np.sin(TAU*f*w*(1+.8*w)) * np.exp(-48*w) * smooth(w/.004)
            score.put("air", at+score.rng.uniform(0,4), drop, 1.5*gain, score.rng.uniform(-.88,.88))
    # Two birds answer from opposite banks. The hollow has no birdsong.
    for j, at in enumerate((1.8, 8.1, 19.4, 38.6, 48.1, 74.2, 91.6, 145.2, 156, 173.1, 187.4)):
        pan = -.72 if j%2 else .79
        for step, f in enumerate((1850, 2430, 2190) if j%2 else (2630, 2140)):
            t = samples(.123 + .044*step)
            pitch = f*(1-.16*np.cos(np.pi*t/t[-1])+.028*np.sin(118*t))
            chirp = np.sin(TAU*np.cumsum(pitch)/SR) * np.sin(np.pi*t/t[-1])**2
            score.put("air", at+.47*step, chirp, .66, pan)


def forest():
    """Canopy Reel · G major · 64 bars in 3/4, 135 bpm."""
    # Gain and room send per instrument; write straight to a stereo pair
    # and a return, avoiding intermediate full-length stem allocations.
    s = Score(135, 64*3, 95371, live={
        "lead": (.29, .76), "bass": (.53, .17), "bed": (.31, 1.02),
        "bells": (.43, .66), "drums": (.4, .29), "air": (.037, .51)})
    chords = {
        "G": (31,43,50,55,59,62,67), "C": (36,48,55,60,64,67,71),
        "D": (38,50,57,62,66,69,74), "e": (40,47,52,55,59,64,67),
        "a": (33,45,52,57,60,64,67), "b": (35,47,54,59,62,66,69),
        "i": (35,43,50,55,59,62,67), "A": (33,45,52,57,61,64,67),
        "s": (38,45,50,57,62,67,69),
    }
    keys = dict(zip("DEFGABcXdefga_", [62,64,66,67,69,71,72,73,74,76,78,79,81,None]))
    # Each phrase lasts six eighths. Raised C appears just before the canopy opens.
    parts = [
        # Plucked call under the three intertwined root arches.
        ("GiCDGeaD", ["B1d1G2A2","B3G1D2","E1G1c2B2","A3_1D2",
                      "G1B1d2g2","e3B1G2","A2c1B1A2","F3D1E1F1"]),
        # The flute unfurls as the creek falls away.
        ("GeCDibAD", ["G2D1G1B2","e3d1B2","c2G1c1e2","d2A2F2",
                      "G1A1B2d2","f3d1B2","X1e1g2e2","f3A1B1c1"]),
        # Sunlit crown and a distant answer above the boughs.
        ("GDCieaDG", ["d2G1A1B2","A3F1D2","c2e1d1c2","B2G2D2",
                      "E1G1B2e2","c3e1g2","f2A1d1c2","B4_1d1"]),
        ("CGeDaibD", ["e1d1c2G2","B2d2G2","B1G1e2d2","A3d1f2",
                      "e1c1A2E2","G1B1d2B2","F1B1f2d2","A3F1D2"]),
        # The first falling figures cue a fast dive; the second echo
        # carries the unboosted line through the heartwood.
        ("eCbCaGeD", ["B3e2d1","c2G2E2","F3B3","G3E3",
                      "A2E1A1c2","B4G2","E3G3","F4_2"]),
        ("eaCbeCsD", ["e3B3","c3A3","G3E3","B4_2",
                      "E1G1B2e2","G1c1e2g2","d3A1G2","F3D1E1F1"]),
        # Lotus run. The flute and right hand swap the two parts of the hook.
        ("GiCDGeaD", ["B1d1G2A2","B3G1D2","E1G1c2e2","d3A1F2",
                      "G1B1d2g2","B1e1g2e2","c1A1E2G2","A3d1e1f1"]),
        ("GDCieaCD", ["g2d1B1G2","A2F2D2","G1c1e2g2","d3B1G2",
                      "E1G1B2e2","c2e2A2","G1E1c2B2","A3D1F1A1"]),
    ]
    bar = 0
    for harmony, phrases in parts:
        for i, (letter, phrase) in enumerate(zip(harmony, phrases, strict=True)):
            t = bar*3
            notes = chords[letter]
            hollow = 34 <= bar < 46
            chorus = 16 <= bar < 32 or bar >= 48
            power = .45 if hollow else (1.04 if chorus else .89)
            # Plucked bass and short, alternating upward bows.
            s.bow("bass", t, notes[0], 2.75, .69, 0, "bass", 1)
            s.ring(t, notes[1], .63, -.09, "harp", "bass")
            for j in (1, 2):
                s.bow("bass", t+j, notes[j+1], .52, .69*power, -.22 if j==1 else .21,
                      players=2, short=True)
            for k in (2, 3, 4):
                s.bow("bed", t, notes[k], 2.84, .5 if hollow else .43,
                      .3*(k-3), "choir" if hollow else "bow", 2)
            # The harp rolls across the bar. In the trunk the right hand
            # descends across two octaves with a sequence of dimming echoes.
            if hollow:
                for j, k in enumerate((6,5,4,3,5,4,3,2,4,3,2,1)):
                    key = notes[k]+(12 if j < 8 else 0)
                    at = t+j*.25
                    pan = .58-j*.101
                    s.ring(at, key, .58 if j%4==0 else .35, pan, "harp")
                    for delay, amp in ((.75,.148), (1.5,.079), (2.25,.042)):
                        s.ring(at+delay, key, amp, -pan, "harp")
            else:
                figure = (2,4,3,5,4,6) if bar%2==0 else (3,5,4,2,6,4)
                for j, k in enumerate(figure):
                    s.ring(t+j*.5, notes[k]+(12 if j%2 else 0),
                           .41 if j%2 else .51, -.5 if j%2 else .43, "harp")
                if chorus or i%4 == 3:
                    for j, k in enumerate((2,3,4,5,6)):
                        s.ring(t+2.5+j*.095, notes[k]+12, .2, -.46+.23*j, "harp")
            offset = 0
            for pitch, count in zip(phrase[::2], phrase[1::2], strict=True):
                key, length = keys[pitch], int(count)/2
                at = t+offset
                if key is not None:
                    harp_solo = bar < 4 or 36 <= bar < 44 or (48 <= bar < 56 and i%2==0)
                    s.ring(at, key+12, .92 if harp_solo else .53, .08, "harp", "lead")
                    if not harp_solo:
                        wood_flute(s, at, key, length-.051, .93 if length>=1 else .83, -.09)
                    if chorus and offset == 0:
                        s.bow("bed", at, key-12, 1.44, .47, .21, players=2)
                    if harp_solo and length >= 1 and not hollow:
                        s.ring(at+.25, key-12, .61, -.36, "harp", "lead")
                offset += length
            assert offset == 3
            # Seed-pod shakes and palm taps: a two-against-three skipping pulse.
            if not hollow:
                for beat in ((0, 1.5, 2.5) if i%2 else (0, 1.5)):
                    s.hit(t+beat, 0, (.82 if not beat else .53)*power)
                for beat in (1,2):
                    s.hit(t+beat, 2, .47*power, -.29 if beat==1 else .31)
                    s.shimmer(t+beat, .32, .069*power, .34)
                for j in range(6):
                    s.shimmer(t+j*.5, .22 if j%2==0 else .39,
                              (.043 if j%2 else .025)*power, -.56 if j%2 else .51)
                if i%4==3:
                    for j in range(4):
                        s.hit(t+2+j*.25, 3-j%3, .32*power, .42-.28*j)
            else:
                s.hit(t, 1, .42)
                s.hit(t+1.5, 2, .31, -.27)
            if bar in (4, 8, 16, 24, 34, 46, 48, 56):
                s.shimmer(t-2, 2, .133, -.58, True)
                s.shimmer(t, 4, .138, .49)
            bar += 1
    assert bar == 64
    creek(s)
    audio = s.mix(dynamics=[(0, -.6), (12, .35), (19, -.66), (44, -.17), (49, 1.07),
                            (66, .25), (78, .93), (96, -.52), (104, -.9), (115, -1.8),
                            (127, -.88), (138, -.3), (144, 1.24), (159, .29), (174, 1.27),
                            (186, .42), (192, -.6)])
    return splice(audio)


def splice(audio):
    # Pick a gentle two-channel splice just ahead of the opening pluck,
    # leaving the period and every sample of the circular mix intact.
    lead_in = audio[-SR//20:-SR//250]
    cost = np.abs(lead_in[1:]) + 2*np.abs(np.diff(lead_in, axis=0))
    return np.roll(audio, SR//20-1-np.argmin(cost.max(axis=1)), axis=0)


@lru_cache(None)
def plectrum(key, steel):
    """A single soft nylon string or a bright paired mandolin course."""
    f = 440 * 2**((key-69)/12)
    t = samples(.77 if steel else 1.05)
    phase = TAU*f*(t-.00014*np.exp(-63*t))
    sound = np.zeros_like(t)
    for n in range(1, 17):
        if f*n > 15000:
            break
        angle = n*phase*(1+.000047*n*n)
        tune = np.sin(angle)
        if steel:
            tune = .61*tune + .52*np.sin(angle*1.004)
        pick = np.sin(.51*n if steel else .92*n) / n**(1.09 if steel else 1.45)
        bridge = 1+.37*np.exp(-.5*((f*n-1520)/430)**2)
        sound += tune*bridge*pick*np.exp(-t*((7.8 if steel else 5.1)+.69*n))
    return sound*smooth(t/.0018)*smooth((t[-1]-t)/.024)


def waterfall(s):
    # A low, broad roar below the cascades; above it, intermittent drifting spray.
    for j in range(56):
        t = samples(s.beat*7)
        pan = (.6,-.75,.77,-.4)[j%4]
        wet = 1.1 if 2 <= j <= 12 or 23 <= j <= 36 else .47
        at = j*4-3
        whitewater = color_noise(t, [(0,0),(50,.015),(180,.56),(385,1),(760,.53),(1700,.23),(5000,0)])
        whitewater *= np.sin(np.pi*t/t[-1])**2 * (.85+.15*np.cos(t*9.7))
        s.put("air", at, whitewater, wet, pan)
        mist = color_noise(t, [(0,0),(800,.07),(3200,.86),(5600,1),(9300,.33),(13600,0)])
        mist *= smooth(t/.68) * smooth((t[-1]-t)/1.84)
        s.put("air", at+1.5, mist, wet*s.rng.uniform(.23,.47), -pan)
    # Fork-tailed swallows dive together through the first broken arcade.
    for j, at in enumerate((.65, 5.1, 11.8, 17.4, 56.6, 136.8, 166.2, 197.3, 213.5)):
        for k in range(3):
            t = samples(.108+.047*k)
            f = (2580-267*k) * (1+.18*np.sin(4.7*t/t[-1])+.063*np.sin(126*t))
            trill = np.sin(TAU*np.cumsum(f)/SR)*np.sin(np.pi*t/t[-1])**2
            s.put("air", at+.49*k, trill, .67, (-.83+.37*k)*(-1)**j)


def falls():
    """Seven Golden Arches · A major · 64 bars in 7/8, 153.6 quarter notes/min."""
    s = Score(153.6, 64*3.5, 8167, live={
        "lead": (.34,.63), "bass": (.54,.15), "bed": (.32,.77),
        "bells": (.49,.49), "drums": (.42,.27), "air": (.029,.39)})
    chords = {
        "A": (33,45,52,57,61,64,69), "E": (40,47,52,56,59,64,68),
        "D": (38,45,50,57,62,66,69), "b": (35,47,54,59,62,66,71),
        "f": (42,49,54,57,61,66,69), "d": (38,45,50,57,62,65,69),
        "C": (36,43,48,55,60,64,67), "H": (34,46,53,58,62,65,70),
        "G": (31,43,50,55,59,62,67), "s": (40,47,52,57,59,64,69),
    }
    # X, Y and Z are F#, G# and C# respectively. H is the borrowed Bb.
    keys = dict(zip("CDEFXGYAHBcZdefxya_",
                    [60,62,64,65,66,67,68,69,70,71,72,73,74,76,77,78,80,81,None]))
    sections = [
        # Three quick notes flick up under a broken arch. A trumpet replies.
        ("ADEAfDbE", ["A1Z1e1B2A2","X3A2d2","Y1B1e1d2B2","Z3A2E2",
                      "X1A1Z1e2x2","d3A2X2","B1d1x1e2d2","B3Y2E2"]),
        # Behind the falls: a close, darker cadence and a distant reply.
        ("dCHAdCHA", ["F2A1d2A2","G2E1C2E2","F1H1d1f2d2","Z4A1_2",
                      "A1d1f1e2d2","c2G1E2G2","H1A1F1D2F2","E3Z2A2"]),
        # Over the turquoise bend, back into the sunlight.
        ("ADbEADEs", ["e3Z2A2","d1A1X1A2d2","B1X1D1X2B2","Y3B2e2",
                      "Z2e1a2e2","x3d2A2","Y1B1e1y2e2","B3A2E2"]),
        # The two rising scales frame both the fast and the relaxed line
        # past the pouring amphora, with an octave drop at each crest.
        ("fDbEADEs", ["X2Z1A2X2","A1d1x1d2A2","B2d1x2B2","Y1B1e1B2e2",
                      "A1B1Z1e2Z2","d1e1x1A2d2","e1x1y1a2y2","a2E1B2A2"]),
        ("ADfDbEAE", ["A2Z1e2A2","X1A1d1x2d2","e1x1a1Z2A2","X1A1d1A2d2",
                      "B1Z1d1x2d2","e1x1y1a2y2","a3A2e2","B1Y1E1B2E2"]),
        # Turning eddies, rotate the accent from 3+2+2 to 2+2+3.
        ("dCHAGDbE", ["d2A2F1A1d1","e2c2G1E1C1","D2F2H1A1F1","E2Z2A3",
                      "B2d2G1A1B1","A2X2D1X1A1","B2d2x1e1d1","B2Y2E3"]),
        # Terraces and the final spillway.
        ("ADEAfDbE", ["A1Z1e1B2A2","X3A2d2","Y1B1e1d2B2","Z2e1a2e2",
                      "X1A1Z1e2x2","d3A2X2","B1d1x1e2d2","e3B2E2"]),
        ("ADbEADEs", ["e1Z1A1B2Z2","d3x2d2","B1X1D1X2B2","Y2e1y2e2",
                      "a3e2Z2","d1A1X1A2d2","B1Y1E1Y2B2","A3_1E1X1Y1"]),
    ]
    # Castanet shells, two sizes with a slightly staggered closing click.
    t = samples(.072)
    shells = []
    for f in (1310, 1654):
        click = np.sin(TAU*f*t) + .69*np.sin(TAU*f*1.76*t) + .4*np.sin(TAU*f*2.59*t)
        shells.append(click*np.exp(-89*t)*smooth(t/.00086)*smooth((t[-1]-t)/.008))

    bar = 0
    for harmony, phrases in sections:
        for i, (letter, phrase) in enumerate(zip(harmony, phrases, strict=True)):
            at = bar*3.5
            chord = chords[letter]
            corridor = 8 <= bar < 16
            lift = 24 <= bar < 40
            eddies = 40 <= bar < 48
            push = .56 if corridor else (.8 if eddies else (1.07 if lift or bar >= 48 else .96))
            accents = (0,2,4) if eddies else (0,3,5)
            # Muted bass, open fifths and syncopated nylon strums.
            s.bow("bass", at, chord[0], 3.29, .67, 0, "bass", 1)
            for j, step in enumerate(accents):
                t = at+.5*step
                s.put("bass", t, plectrum(chord[1+j%2],False), .68*push, -.1)
                for r in range(4):
                    key = chord[2+r] if j!=1 else chord[6-r]
                    s.put("bells", t+r*.024, plectrum(key,False), (.54-.063*r)*push, -.52+.23*r)
                if not corridor:
                    for r in range(2):
                        s.put("bells", t+.52+r*.024, plectrum(chord[5-r],False), .25, .58)
            for k in (2,3,4):
                s.bow("bed", at, chord[k], 3.37, .43 if corridor else .47,
                      (k-3)*.29, "choir" if corridor else "bow", 2)
            # Tremolo plectrum strikes, bright open trumpet replies. Inside
            # the golden corridor each phrase comes back from the far wall.
            offset = 0
            for name, count in zip(phrase[::2], phrase[1::2], strict=True):
                key = keys[name]
                length = int(count)/2
                if key is not None:
                    t = at+offset
                    horn = (i%4>=2 or lift or bar>=48) and not corridor
                    if horn:
                        s.bow("lead", t, key, length-.093, .77, -.07, "brass", 3)
                    if not horn or lift or i%2==0:
                        steel = plectrum(key, True)
                        for j in range(int(count)*2):
                            gain = (.9 if j==0 else (.58 if j%2==0 else .42)) * (.78 if horn else 1)
                            s.put("lead", t+.25*j+s.rng.normal(0,.007), steel, gain, .11)
                    if corridor:
                        s.ring(t, key+12, .41, -.24, "glock")
                        s.put("lead", t+.87, plectrum(key, True), .33, -.7)
                        s.put("lead", t+1.74, plectrum(key, True), .19, .67)
                    if lift or bar>=48:
                        s.bow("bed", t, key-12, length-.06, .57, .23, "bow", 2)
                offset += length
            assert offset == 3.5
            if bar in (27, 28, 29, 35, 36, 37):
                for j, k in enumerate((2,3,4,5,6,4,5,6)):
                    s.put("bells", at+1.5+j*.25, plectrum(chord[k]+12,True), .44, -.65+.18*j)
            if bar in (30, 38):
                for j, k in enumerate((6,5,4,3,2,1)):
                    s.ring(at+.5+j*.25, chord[k]+12, .39, .65-.26*j, "harp")
            # Frame drum and tambourine outline the unequal groups.
            for j, step in enumerate(accents):
                t = at+.5*step
                s.hit(t, (0,2,1)[j], push*(.86 if j==0 else .58), (0,-.21,.25)[j])
                if not corridor or i%2:
                    s.put("drums",t+.54, shells[j%2], .37*push, -.41)
                    s.put("drums",t+.593, shells[1-j%2], .22*push, .31)
                    s.shimmer(t+.46, .38, .088*push, .52)
            if not corridor:
                s.hit(at+1, 3, .36*push, -.35)
                for j in range(7):
                    s.shimmer(at+.5*j, .24, .039*push, -.43 if j%2 else .38)
            if i in (3,7):
                for j in range(6):
                    s.put("drums", at+2.63+j*.14, shells[j%2], (.21+.04*j)*push, -.47+.15*j)
            if i == 0 or bar in (30,38):
                s.shimmer(at-1.75, 1.75, .16, .54, True)
                s.shimmer(at, 3.4, .17, -.46)
            bar += 1
    assert bar == 64
    waterfall(s)
    audio = s.mix(dynamics=[(0, -.21), (14, .59), (25, .27), (31, -.64), (43, -.8), (56, .69),
                            (69, -.07), (84, .53), (98, .85), (105, 1.2), (112, .3), (133, 1.22),
                            (140, -.8), (155, -1.04), (167, .33), (182, 1), (201, .29),
                            (215, 1.11), (224, -.21)])
    return splice(audio)


@lru_cache(None)
def oud(key):
    """Fretless paired strings, a soft pick and a short pear-shaped body resonance."""
    t = samples(.96)
    f = 440*2**((key-69)/12)
    angle = TAU*f*(t-.00034*np.exp(-42*t))
    tone = np.zeros_like(t)
    for n in range(1, 14):
        if n*f > 15300:
            break
        phase = angle*n*(1+.000018*n*n)
        body = 1+.44*np.exp(-.5*((n*f-460)/160)**2)
        pick = np.sin(n*.81)*np.cos(n*.32)*body / n**1.28
        pair = np.sin(phase)+.72*np.sin(phase*1.0023+.11)
        tone += .65*pick*pair*np.exp(-t*(5.3+n*.84))
    return tone*smooth(t/.0023)*smooth((t[-1]-t)/.018)


@lru_cache(None)
def goblet(stroke, variant):
    """Three finger positions on the same ceramic drum: dum, tek and ka."""
    base = (104, 296, 412)[stroke]*(1+.013*variant)
    t = samples((.69, .28, .19)[stroke])
    fall = t-.006*np.exp(-64*t)-.003*np.exp(-19*t)
    skin = np.zeros_like(t)
    for i, ratio in enumerate((1,1.61,2.14,2.69,3.32)):
        damp = (8.1+10*stroke)*(1+.51*i)
        skin += np.sin(TAU*base*fall*ratio+.49*i)*np.exp(-t*damp)/(1+.88*i)
    snap = color_noise(t, [(0,0),(510,.12),(2100,1),(7300,.58),(14000,0)])
    skin += (.19+.13*stroke)*snap*np.exp(-t*(108-17*stroke))
    return np.tanh(skin*1.22)*smooth(t/.0012)*smooth((t[-1]-t)/.021)


def reed(s, at, key, length, level, turn):
    # A breath-driven double reed. Scoop into the attack and flick the
    # upper finger hole on long syllables instead of retriggering the note.
    t = samples(s.beat*length+.065)
    f = 440*2**((key-69)/12)
    bend = -.59*np.exp(-t*48) + .073*np.sin(t*TAU*5.63)*smooth(t/.18)
    if turn:
        bend += turn*smooth((t-.068)/.017)*smooth((.153-t)/.026)
    phase = np.cumsum(TAU*f/SR*np.exp2(bend/12), dtype=np.float64)
    sound = np.sin(phase) + .23*np.sin(2*phase) + .36*np.sin(3*phase)
    sound += .094*np.sin(4*phase) + .13*np.sin(5*phase) + .045*np.sin(7*phase)
    air = color_noise(t, [(0,0),(680,.14),(2200,1),(5700,.32),(11400,0)])
    sound += air*(.023+.086*np.exp(-t*39))
    sound *= smooth(t/.026)*smooth((t[-1]-t)/.073)
    s.put("lead", at-.026, sound, level, .09)


def desert_wind(s):
    for j in range(52):
        at = 4*j-2
        pan = (-.72,.37,.78,-.55)[j%4]
        t = samples(s.beat*6.2)
        gust = color_noise(t, [(0,0),(105,.08),(360,1),(770,.54),(1450,.09),(4900,0)])
        dust = color_noise(t, [(0,0),(1200,.04),(4800,.66),(7100,1),(12400,.13),(16200,0)])
        env = np.sin(np.pi*t/t[-1])**2
        s.put("air", at, gust*env, .43 if 27 <= j < 36 else .93, pan)
        s.put("air", at+.43, dust*env*(.69+.31*np.cos(15.7*t)), .31, pan*.57)
    # A small procession crosses from the market to the far dune.
    for j, at in enumerate((-3, 17, 33, 82, 158, 179, 187, 191, 196, 201)):
        pan = -.75+.16*j
        for step, key in enumerate((76,83,80,76)):
            s.ring(at+.42*step+s.rng.uniform(-.1,.1), key, .86-.11*step, pan, "ice", "air")


def dunes():
    """The Copper Meridian · E–F–G#–A · 52 bars in 4/4 at 142.4 bpm."""
    s = Score(142.4, 52*4, 78167, live={
        "lead": (.29,.69), "bass": (.48,.19), "bed": (.31,.91),
        "bells": (.5,.6), "drums": (.45,.28), "air": (.033,.58)})
    chords = {
        "E": (40,47,52,56,59,64), "F": (41,48,53,57,60,65),
        "a": (33,40,48,52,57,60), "d": (38,45,50,53,57,62),
        "C": (36,43,48,52,55,60), "b": (35,41,50,53,59,62),
    }
    keys = dict(zip("CDEFGXABcdefxa_", [60,62,64,65,67,68,69,71,72,74,76,77,80,81,None]))
    sections = [
        # The pilgrim tower: an exposed oud figure answered by a reed.
        ("EFEa", ["E2F1X1A2X2","F3A1c2A2","X1A1B2E3F1","E2A1B1c2B2"]),
        # Copper rings, with high chime streaks in opposite directions.
        ("dFbE", ["A2d1c1A2F2","c3A1F2A2","B1c1d2F2D2","E3F1X2B2"]),
        # A wake of blue sand, then a loping answer through the fox rocks.
        ("aCdEaFdE", ["c3e1A2B2","c1G1E2G3c1","d2A1F1D2F2","X4E1F1X2",
                      "A1B1c2e2c2","F2A1c1f2e2","d3c1A2F2","X2B1A1X2E2"]),
        # Through the wind vault and the comet gate.
        ("EFaEdFaE", ["E2X1A1B3X1","A2c1A1F2A2","e3c1A2E2","X1A1B2e4",
                      "f2d1A1F2A2","c2A2F3A1","c1d1e2a2e2","B4X2E2"]),
        ("aCdE", ["A3B1c2e2","G2c1e1G3E1","F1A1d2c2A2","B2X1F1E4"]),
        # Stairs and underground observatory; the refrain is picked in
        # the low register against long reflections of the astrolabe.
        ("EFdEaFbE", ["E2F1X1A2X2","F4C2F2","A3F1D2F2","E4_2B2",
                      "A2c2e3c1","A3F1c2A2","B1c1d2F3D1","E2F1X1B4"]),
        # Light well and glass gardens.
        ("aFdEaCdE", ["A2B1c1e2a2","f3e1c2A2","A2d1f1d2A2","B2X1F1E4",
                      "A1c1e2a3e1","G2c1G1E2G2","d2A1F1D2F2","E1F1X2B4"]),
        # Caravan. The upper melody circles back to the opening call.
        ("EFEadFbE", ["E2F1X1A2X2","F2A1c1f2e2","X1A1B2e3B1","A2c1e1a2e2",
                      "f2d1A1F2A2","c3A1F2A2","B2d1c1B2F2","E4_1B1X1F1"]),
    ]

    def strike(at, stroke, gain, pan):
        voice = goblet(stroke, int(s.rng.integers(-1,2)))
        s.put("drums", at+s.rng.normal(0,.006), voice, gain*s.rng.uniform(.95,1.05), pan)

    bar = 0
    for harmony, phrases in sections:
        for i, (letter, phrase) in enumerate(zip(harmony, phrases, strict=True)):
            t = 4*bar
            chord = chords[letter]
            vault = 28 <= bar < 36
            high = 16 <= bar < 24 or 36 <= bar < 48
            force = .54 if vault else (1.04 if high else .91)
            s.bow("bass", t, chord[0], 3.85, .68, 0, "bass", 1)
            for beat, k in ((0,1),(1.75,2),(2.5,1),(3.5,2)):
                s.put("bass", t+beat, oud(chord[k]), .69*force, -.12)
            for k in (2,3,4):
                s.bow("bed", t, chord[k], 3.86, .47 if vault else .39,
                      (k-3)*.27, "choir" if vault else "bow", 2)
            # Interlocking down and up strokes leave holes for the drum.
            for j, k in enumerate((2,4,3,5,2,3,4,5) if i%2==0 else (1,3,5,4,2,5,4,3)):
                at = t+j*.5+(.047 if j%2 else 0)
                s.put("bells", at, oud(chord[k]), .52 if j%2 else .61, .42 if j%2 else -.49)
                if j in (1,4,6) and not vault:
                    s.put("bells", at+.25, oud(chord[5]+12), .31, -.33)
            offset = 0
            for name, count in zip(phrase[::2], phrase[1::2], strict=True):
                key, length = keys[name], int(count)*.5
                if key is not None:
                    at = t+offset
                    solo = (bar in (0,1) or 28 <= bar < 34 or (i==3 and bar < 16))
                    if not solo:
                        neighbor = 1 if name in "EBe" else 2
                        reed(s, at, key, length-.053, .79 if length>=1 else .68,
                             neighbor if length>=1 and (offset==0 or high) else 0)
                    for j in range(int(count)):
                        gain = (.98 if j==0 else .64) * (1.14 if solo else .52)
                        s.put("lead", at+j*.5, oud(key), gain, -.17)
                    if solo:
                        s.put("lead", at+.25, oud(key-12), .69, .31)
                    if vault:
                        s.ring(at+.78, key+12, .25, .6, "glock")
                        s.ring(at+1.56, key, .14, -.54, "glock")
                    if high:
                        s.bow("bed", at, key-12, length-.07, .49, -.21, players=2)
                offset += length
            assert offset == 4
            if bar in (3,5,12,22,27,34,36,43,48):
                scale = (76,77,80,81,83,84,86,88)
                if bar in (5,22,34,43):
                    scale = scale[::-1]
                for j, key in enumerate(scale):
                    s.ring(t+2.54+j*.182, key, .25+.016*j, -.77+.22*j, "glock")
            # Low center strokes on one and three. Rim strikes anticipate
            # the accents; the hands alternate in a rolling pickup.
            for beat in ((0,2) if i%2 else (0,2,2.75)):
                strike(t+beat, 0, force*(.95 if beat==0 else .72), 0)
            if not vault or i >= 5:
                for j, beat in enumerate((.5,1.5,2.46,3,3.75)):
                    strike(t+beat, 1+j%2, force*(.4 if j%2==0 else .57), .27 if j%2 else -.36)
                for j in range(8):
                    s.shimmer(t+j*.5, .32 if j%2 else .2, .052*force if j%2 else .029, -.49 if j%2 else .48)
                if i%4 == 3 or bar in (4,18,38,50):
                    for j in range(7):
                        strike(t+3.11+j*.125, 1+j%2, (.21+.04*j)*force, -.51+.17*j)
            else:
                strike(t+1.5, 1, .32, -.31)
            if i == 0:
                s.shimmer(t-2.4, 2.4, .14, -.53, True)
                s.shimmer(t, 3.4, .13, .55)
            bar += 1
    assert bar == 52
    desert_wind(s)
    audio = s.mix(dynamics=[(0,.21), (8,.5), (16,.93), (26,.6), (34,-.23), (48,.25), (63,.37),
                            (74,1.05), (89,.57), (98,.25), (110,-.73), (120,-1.19), (131,-.57),
                            (143,.23), (151,1.36), (170,.72), (181,1.07), (198,.51), (208,.21)])
    return splice(audio)


def concertina(s, part, at, key, length, level, pan):
    """Two banks of free reeds, with a puff of air as the valve opens."""
    t = samples(s.beat*length+.062)
    f = 440*2**((key-69)/12)
    bend = t+.00038*np.exp(-43*t)+.000053*np.sin(TAU*4.8*t)
    tone = np.zeros_like(t)
    for detune in (.9978, 1.0022):
        phase = TAU*f*detune*bend
        tone += .51*np.sin(phase)+.19*np.sin(phase*2)+.113*np.sin(phase*3)
        tone += .069*np.sin(phase*4)+.037*np.sin(phase*6)+.02*np.sin(phase*7)
    hiss = color_noise(t, [(0,0),(270,.04),(1190,1),(3900,.51),(9800,0)])
    tone += .075*hiss*np.exp(-t*29)
    tone *= smooth(t/.025)*smooth((t[-1]-t)/.065)*(.92+.08*np.cos(13*t))
    s.put(part, at-.028, tone, level, pan)


def harvest_air(s):
    # The wind changes direction as the rows of wheat ripple in succession.
    for j in range(54):
        t = samples(s.beat*7.5)
        env = np.sin(np.pi*t/t[-1])**2
        low = color_noise(t, [(0,0),(90,.03),(230,1),(450,.48),(1290,.06),(3400,0)])
        ears = color_noise(t, [(0,0),(900,.04),(3700,.5),(7100,1),(11800,.19),(16200,0)])
        pan = .76*np.cos(.83*j)
        s.put("air", 4*j-3, low*env, 1.09 if 20 <= j < 30 else .61, pan)
        s.put("air", 4*j-2, ears*env*(.72+.28*np.cos(t*19)), .27, -pan)
    # Small groups of swallows make rising and descending calls in flight.
    for i, at in enumerate((.8, 4.7, 13.5, 33.1, 39., 56., 59.8, 78.3, 87.8, 99.,
                            112.5, 136.8, 147.7, 165.3, 178.1, 197.5, 204.1)):
        for j, f in enumerate((2630,3170,2240) if i%2 else (2040,2380)):
            t = samples(.12+.027*j)
            u = t/t[-1]
            pitch = f*(.86+.22*np.sin(4.2*u+j*.95)+.023*np.sin(t*195))
            call = np.sin(TAU*np.cumsum(pitch, dtype=np.float64)/SR)*np.sin(np.pi*u)**2
            s.put("air", at+.36*j, call, .75-.09*j, (.73-.23*j)*(-1)**i)
    # A distant steam whistle in open fifths. A short press and a longer
    # answer pass across the bridge, with four valve puffs per rotation.
    for start, gain, reverse in ((18,1.,1), (119,.69,-1)):
        for off, length, pan in ((0,.82,-.67), (1.21,2.72,-.28)):
            t = samples(s.beat*length)
            pressure = smooth(t/.076)*smooth((t[-1]-t)/.117)
            bend = 1-.058*(1-pressure)+.0021*np.sin(t*37)-.032*t
            wave = TAU*np.cumsum(bend, dtype=np.float64)/SR
            sound = np.sin(wave*293.66)+.72*np.sin(wave*440)+.43*np.sin(wave*587.33)
            sound += .27*color_noise(t, [(0,0),(420,.08),(1250,1),(5500,.13),(11000,0)])
            s.put("air", start+off, sound*pressure, 1.59*gain, reverse*pan)
        for j in range(36):
            t = samples(.19)
            steam = color_noise(t, [(0,0),(80,.06),(290,1),(1100,.52),(4700,.14),(9100,0)])
            steam *= smooth(t/.012)*np.exp(-19*t)*smooth((t[-1]-t)/.023)
            level = (1.47 if j%4==0 else 1.12)*np.sin(np.pi*j/35)
            s.put("air", start-.4+j*.302, steam, gain*level, reverse*(j/21-.83))


def meadow():
    """Turn the Sails · D major · 108 bars of polka at 144 bpm."""
    s = Score(144, 216, 82073, live={
        "lead": (.3,.63), "bass": (.49,.18), "bed": (.31,.76),
        "bells": (.42,.55), "drums": (.43,.27), "air": (.038,.57)})
    # Two 2/4 bars to each line. The first two pitches alternate under
    # offbeat bellows chords, the last four are the mandolin voicing.
    chords = {
        "D": (38,45,54,57,62,66), "A": (33,40,52,57,61,64),
        "G": (31,38,55,59,62,67), "b": (35,42,54,59,62,66),
        "e": (40,47,55,59,64,67), "f": (42,37,54,57,61,66),
    }
    keys = dict(zip("DEFGABcdefga_", [62,64,66,67,69,71,73,74,76,78,79,81,None]))
    hook = ["F1A1d2A1F1D2", "E1F1E1D1c2A2", "G2B1d1B1G1D2", "F3E1D2A2"]
    sections = [
        ("DA", ["D2F2A3F1","E2_2A1B1c2"]),
        # Flour mill and viaduct. Reed and whistle exchange the refrain.
        ("DAGDbGeA", hook + ["B2d1e1f2d2","g1f1e1d1B2G2","E1G1B2e3d1","c3B1A2_2"]),
        # Apple trees. The dance tune travels up the fiddle's strings.
        ("GDADeGbA", ["B1d1g2f1e1d2","f2A2F3A1","c1d1e1c1A2E2","D4_1F1G1A1",
                      "B1G1E2G1B1e2","d2B2G3A1","B2d2f1e1d2","c3B1A2c2"]),
        # Wind falls away at the foot of the hill.
        ("bfGA", ["d4B3A1","F4A2c2","B3A1G2B2","A2B1c1e2_2"]),
        # Steep climb and bright pinwheel. Long upper strings and open sky.
        ("DGbeGDAA", ["A2d2f3e1","d3B1G2B2","B1d1f2a3f1","g2e2B3A1",
                      "G1B1d2g2B2","f2e1d1A2F2","E2A2c1d1e2","e4_1c1B1A1"]),
        ("DAGD", hook),
        # A winding road down to the summer fair.
        ("bGDeGAfA", ["d1c1B2F1A1B2","G2D2B3d1","A1F1D2F1A1d2","e3d1B2G2",
                      "B1d1g2d1B1G2","A1B1c1d1e2A2","c3A1F2A2","E2A1B1c2A2"]),
        ("GDGA", ["g2f1e1d2B2","A3F1D2F2","G2B1d1g1f1e2","c3B1A2_2"]),
        # The fairground band hands the tune back to the opening pickup.
        ("DAGDbGAD", hook + ["B1d1f2a2f2","g3f1d2B2","c1d1e2A1B1c2","d4A2F1E1"]),
    ]
    bar = 0
    for harmony, lines in sections:
        for i, (name, phrase) in enumerate(zip(harmony, lines, strict=True)):
            at = 4*bar
            chord = chords[name]
            valley = bar < 2 or 18 <= bar < 22
            soaring = 22 <= bar < 30 or 42 <= bar < 46
            fair = bar >= 46
            power = .68 if valley else (1.05 if fair or soaring else .92)
            for beat in range(4):
                t = at+beat
                key = chord[beat%2]
                s.bow("bass", t, key, .8 if soaring else .63, .67*power, 0, "bass", 1)
                s.put("bass", t, plectrum(key+12,False), .54*power, -.16)
                # Downbow, then a slightly delayed offbeat with alternating hands.
                for j in range(3):
                    k = chord[2+j if beat%2==0 else 4-j]
                    s.put("bells", t+.523+j*.022, plectrum(k,True), .42*power, -.54+.17*j)
                    if not valley and not soaring:
                        concertina(s, "bed", t+.537, k, .26, .24*power, .46)
                s.hit(t, 0 if beat%2==0 else 2, (.78 if beat%2==0 else .46)*power)
                s.shimmer(t+.53, .36, .068*power, .58 if beat%2 else -.52)
                if not valley:
                    s.hit(t+.505, 3, (.25 if beat%2==0 else .34)*power, -.29)
            if valley or soaring or fair:
                for j in range(2,5):
                    s.bow("bed", at, chord[j], 3.75, .45 if soaring else .34, (j-3)*.31, players=2)
            offset = 0
            for note, count in zip(phrase[::2], phrase[1::2], strict=True):
                k, length = keys[note], int(count)*.5
                if k is not None:
                    t = at+offset+(.035 if offset%1 else 0)
                    if valley or soaring or i in (2,3,6,7):
                        wood_flute(s, t, k, length-.064, .75 if length >= 1 else .65, .13)
                    else:
                        concertina(s, "lead", t, k, length-.074, .79, -.07)
                    if 10 <= bar < 18 or soaring or fair:
                        s.bow("lead", t, k-12 if soaring else k, length-.09, .64, -.24, players=2)
                    else:
                        s.put("lead", t, plectrum(k,True), .79, -.34)
                    if length >= 1.5 and not valley:
                        s.ring(t+.51, k+12, .17, .57, "glock")
                        s.put("bells", t+1.03, plectrum(k-12,True), .48, .53)
                offset += length
            assert offset == 4
            if bar in (1,9,17,21,29,33,41,45,53):
                for j in range(6):
                    s.hit(at+2.52+j*.25, 2+j%2, .19+.041*j, -.5+.2*j)
                s.shimmer(at+2, 2, .14, -.56, True)
                s.shimmer(at+4, 2.6, .13, .49)
            if bar in (7,12,20,23,26,28,36,43,49,52):
                scale = (69,71,73,74,76,78,79,81)
                for j, k in enumerate(scale if bar%2==0 else scale[::-1]):
                    s.ring(at+2+j*.25, k, .28, -.63+.18*j, "harp")
            bar += 1
    assert bar == 54
    harvest_air(s)
    audio = s.mix(dynamics=[(0,.05), (8,.46), (19,.71), (29,.29), (50,.69), (64,.44),
                            (75,-.81), (82,-.97), (93,.73), (103,1.19), (117,.29), (130,.58),
                            (140,-.22), (153,.14), (169,.92), (181,.42), (193,.95),
                            (206,.62), (216,.05)])
    return splice(audio)


@lru_cache(None)
def silk_string(key, press):
    """Fingered zither. Left-hand pressure lifts the note behind its bridge."""
    t = samples(1.26)
    f = 440*2**((key-69)/12)
    bend = press*smooth((t-.057)/.143)*smooth((.51-t)/.234)
    bend += .156*np.sin(TAU*5.24*t)*smooth((t-.09)/.21)+.106*np.exp(-t*43)
    phase = np.cumsum(TAU*f/SR*np.exp2(bend/12), dtype=np.float64)
    tone = np.zeros_like(t)
    for n in range(1,14):
        if f*n > 14700:
            break
        body = .83+.39*np.exp(-.5*((f*n-710)/225)**2)
        pick = np.sin(.81*n)*body/n**1.19
        tone += pick*np.sin(phase*n*(1+.000039*n*n))*np.exp(-t*(4.22+.87*n))
    nail = color_noise(t, [(0,0),(130,.12),(1400,1),(3700,.53),(9400,0)])
    tone += .13*nail*np.exp(-t*102)
    return tone*smooth(t/.0016)*smooth((t[-1]-t)/.041)


def bamboo(s, at, key, length, level, ornament):
    # A wide flute aperture, an audible membrane above the overblown
    # notes and a lower grace note at the leading edge of each long breath.
    t = samples(length*s.beat+.1)
    f = 440*2**((key-69)/12)
    breath = smooth(t/.055)*smooth((t[-1]-t)/.123)
    bend = -1.39*np.exp(-t*37)+.138*np.sin(TAU*5.56*t)*smooth((t-.14)/.29)
    if ornament:
        bend += ornament*smooth((t-.112)/.027)*smooth((.224-t)/.051)
    phase = np.cumsum(TAU*f/SR*np.exp2(bend/12), dtype=np.float64)
    tone = np.sin(phase)+.227*np.sin(2*phase)+.156*np.sin(3*phase)
    membrane = np.sin(5*phase+.33*np.sin(phase*2))+.38*np.sin(7*phase)
    tone += (.059+.019*np.sin(t*81))*membrane*breath**2
    air = color_noise(t, [(0,0),(430,.14),(1840,.85),(3710,1),(8700,.18),(14300,0)])
    tone += air*(.047+.164*np.exp(-23*t))
    s.put("lead", at-.079, tone*breath, level, .123)


@lru_cache(None)
def hourglass_drum(side, variant):
    """Open left skin, right stick and muted rim on a two-headed drum."""
    t = samples((.75,.38,.19)[side])
    f = (91,209,406)[side]*(1+.009*variant)
    phase = TAU*f*(t-.0042*np.exp(-63*t)-.009*np.exp(-28*t))
    body = np.zeros_like(t)
    for i, ratio in enumerate((1,1.49,1.92,2.42,3.11,4.28)):
        decay = (7.62,14.1,21.7)[side]*(1+i*.49)
        body += np.sin(ratio*phase+.82*i)*np.exp(-t*decay)/(1+.96*i)
    skin = color_noise(t, [(0,0),(370,.16),(1130,.79),(2810,1),(9200,.14),(14500,0)])
    body += skin*(.22+.18*side)*np.exp(-t*(86-12*side))
    return np.tanh(body*1.32)*smooth(t/.001)*smooth((t[-1]-t)/.022)


def moonlit_water(s):
    # Long, overlapping ripples under the boats, then the swish and small
    # descending droplets at the end of each oar stroke.
    for i in range(48):
        edge = i < 15 or 23 <= i < 30 or i >= 36
        t = samples(s.beat*9)
        lap = color_noise(t, [(0,0),(91,.1),(310,1),(950,.45),(2900,.18),(7000,0)])
        lap *= np.sin(np.pi*t/t[-1])**2*(.78+.22*np.sin(t*7.9))
        pan = .76*np.sin(.78*i)
        s.put("air", 6*i-3, lap, .77 if edge else .26, pan)
        if edge and i%3!=1:
            at = 6*i+s.rng.uniform(.48,4.21)
            t = samples(.67)
            paddle = color_noise(t, [(0,0),(180,.19),(550,.53),(1720,1),(5700,.41),(9800,0)])
            paddle *= smooth(t/.12)*np.exp(-4.79*t)*smooth((t[-1]-t)/.088)
            s.put("air", at, paddle, 1.16, -pan)
            for _ in range(7):
                t = samples(s.rng.uniform(.056,.155))
                f = s.rng.uniform(530,1590)
                drop = np.sin(TAU*f*t*(1+.96*t))*smooth(t/.003)*np.exp(-58*t)
                s.put("air", at+s.rng.uniform(.25,1.27), drop, 1.21, -pan)
    # Small bells above the water. Clusters move from one side of the
    # arcade to the other; the last set wraps into the first measure.
    for i, at in enumerate((3,17,29,52,58,64,70,92,125,146,165,179,225,252,274,286)):
        pan = .71 if i%2 else -.73
        for j, key in enumerate((88,79,84,81,86) if i%2 else (81,84,91,88)):
            s.ring(at+.39*j+s.rng.uniform(-.11,.11), key, .69-.081*j, pan, "ice", "air")


def lantern():
    """Moon on the Oar · 48 bars in 12/8, dotted quarter at 115.2 bpm."""
    s = Score(172.8, 288, 90421, live={
        "lead": (.31,.59), "bass": (.49,.23), "bed": (.31,.88),
        "bells": (.51,.55), "drums": (.46,.34), "air": (.037,.63)})
    # A pentatonic tune over changing bass notes and suspended fourths.
    chords = {
        "a": (33,40,45,52,57,60,64,69), "C": (36,43,48,55,60,64,67,72),
        "G": (31,38,43,50,55,57,62,67), "D": (38,45,50,57,62,64,69,74),
        "e": (40,47,52,55,59,62,67,76),
    }
    keys = dict(zip("CDEGAcdega_", [60,62,64,67,69,72,74,76,79,81,None]))
    motif = ["A2c1e3d2c1A3","G3A2c1d3G2A1","c2d1e2g1e3d2c1","A5G1E3_1G1A1"]
    sections = [
        # Lamp boats, lotus balcony and the jade moon gate.
        ("aGCa", motif),
        ("CDGa", ["E2G1c3A2G1E3","D2E1G2A1d4A2","G3d3c2A1G2D1","E2G1A6_1G1A1"]),
        # A threefold call beneath the lantern galleries.
        ("aDCG", ["A2c1e3_1d1c1A3","A2d1g3_1e1d1A3","G2c1e3_1g1e1c3","d4c2A2G1D3"]),
        ("aGea", ["E1G1A1c3e2d1c3","G1A1c1d3G3D3","E3G2A1e3d3","c2A1G2E1A4_2"]),
        # Up the plum ridge and past the bell tower.
        ("CDae", ["c3e3g2e1c3","d2e1g2a1g4d2","e2d1c2A1e3A3","G3E3e6"]),
        ("GDCa", ["d3g2e1d2c1A3","A3d3a3g2e1","c1d1e1g3e2d1c3","A6_2E1G2A1"]),
        # Tight turns beside the stalls, the confluence, then the crane garden.
        ("aGCD", ["E2G1A2c1A1G1E1A3","D2G1A2d1G1A1G1D3","E1G1c1e2d1c2G1E3","D2E1G3A2c1d3"]),
        ("aGea", ["c4A2E2G1A3","G4D2G2A1d3","e3d2c1G3E3","A4E2A4_2"]),
        # Roofline run. The upper register returns above the paper lights.
        ("DCGe", ["A2d1g3e3d3","G2c1e2g1e3c3","G2A1d2g1a2g1d3","e4d2G3E3"]),
        ("aGDa", ["A2c1e2g1a3e3","g3d3c2A1G3","D2A1d2e1g2e1d3","c3A3E3G2A1"]),
        ("aGCa", motif),
        # Water and bells, leaving the last offbeat free for the pickup.
        ("CDea", ["G2c1e3g3c3","A2d1g3e2d1A3","G2A1e3d2c1G3","A6_2E1G2A1"]),
    ]

    def tap(at, side, gain):
        sound = hourglass_drum(side, int(s.rng.integers(-2,3)))
        s.put("drums", at+s.rng.normal(0,.007), sound, gain, (-.17,.19,.32)[side])

    bar = 0
    for harmony, lines in sections:
        for i, (name, phrase) in enumerate(zip(harmony, lines, strict=True)):
            t = bar*6
            chord = chords[name]
            gallery = 8 <= bar < 12
            dance = 12 <= bar < 16 or 24 <= bar < 28 or 32 <= bar < 43
            high = 16 <= bar < 24 or 32 <= bar < 40
            quiet = bar < 2 or 28 <= bar < 32 or bar >= 46
            power = .61 if quiet else (1.06 if dance else .85)
            s.bow("bass", t, chord[0], 5.77, .72, 0, "bass", 1)
            for j, k in enumerate((0,1,2,1) if i%2==0 else (0,1,2,3)):
                s.put("bass", t+j*1.5, silk_string(chord[k]+12,0), .74*power, -.12)
            for j in (3,4,5):
                s.bow("bed", t, chord[j], 5.83, .5 if high else .36,
                      (j-4)*.31, "choir" if gallery or quiet else "bow", 2)
            # A rolling pluck answers each long note; stretch the string on
            # the second triplet and alternate hands on the short notes.
            pattern = (2,4,5,3,6,4,2,3,5,6,7,4) if i%2==0 else (3,5,6,7,5,4,2,4,5,3,6,4)
            for j, index in enumerate(pattern):
                if quiet and j in (1,4,7,8):
                    continue
                at = t+j*.5+s.rng.normal(0,.011)
                s.put("bells", at, silk_string(chord[index],1.4 if j==3 else 0),
                      (.71 if j%3==0 else .5)*power, -.53 if j%2 else .44)
                if dance and j in (1,5,9):
                    s.put("bells", at+.235, silk_string(chord[index],0), .39, .28)
            offset = 0
            for letter, count in zip(phrase[::2], phrase[1::2], strict=True):
                key = keys[letter]
                length = .5*int(count)
                if key is not None:
                    at = t+offset
                    solo = bar in (0,1,6,28,29,46,47) or (gallery and offset>=3)
                    if not solo:
                        turn = (3 if letter in "AaEe" else 2) if length>=1.5 and i!=3 else 0
                        bamboo(s, at, key, length-.061, .77 if length>=1 else .65, turn)
                    bend = 1.79 if solo and length>=1.5 else .78 if length>=1.5 else 0
                    s.put("lead", at, silk_string(key,bend), 1.14 if solo else .57, -.18)
                    if solo or gallery:
                        s.put("lead", at+.32, silk_string(key-12,0), .67, .49)
                    if gallery:
                        s.ring(at+.77, key+12, .19, -.71, "glock")
                        s.ring(at+1.53, key+12, .097, .68, "glock")
                    if high:
                        s.bow("lead", at, key-12, length-.067, .61, -.22, players=2)
                offset += length
            assert offset == 6
            for beat in ((0,3) if quiet else (0,1.5,3,5)):
                tap(t+beat, 0, power*(.98 if beat==0 else .71))
            for j, beat in enumerate((1,2.5,4.5) if quiet else (0,1,2,2.5,3.5,4.5,5.5)):
                tap(t+beat, 1+j%2, power*(.65 if beat in (0,4.5) else .42))
                if dance:
                    s.shimmer(t+beat, .36, .057, -.54 if j%2 else .56)
            if dance:
                s.hit(t, 0, .69)
                s.hit(t+3, 1, .45)
            if i==3:
                for j in range(6):
                    tap(t+4.53+j*.238, 1+j%2, (.18+.063*j)*power)
                s.shimmer(t+3.92, 2.08, .125, -.46, True)
                s.shimmer(t+6, 3.17, .14, .56)
            if bar in (3,10,16,19,23,29,34,38,43,46):
                for j,k in enumerate((69,72,74,76,79,81,84,86)):
                    s.ring(t+3.1+j*.34, k, .15+.022*j, -.69+.19*j, "glock")
            bar += 1
    assert bar == 48
    moonlit_water(s)
    audio = s.mix(dynamics=[(0,.09), (11,.52), (23,.46), (44,.84), (53,-.33), (67,.32),
                            (79,1.13), (92,.64), (107,1.08), (133,.37), (150,.7), (163,.38),
                            (174,-.78), (188,-.36), (201,.92), (222,.62), (237,1.07),
                            (255,.48), (266,.23), (278,-.42), (288,.09)])
    return splice(audio)


def sky_call(s, at, contour, beats, gain, pan):
    """A rising whale cry with a slowly opening throat and a distant reply."""
    t = samples(beats*s.beat)
    u = t/t[-1]
    course = np.full_like(t, contour[0])
    for i, (lo,hi) in enumerate(zip(contour, contour[1:])):
        course += (hi-lo)*smooth(u*(len(contour)-1)-i)
    course += .092*np.sin(24*t)+.036*np.sin(43*t)+.22*np.sin(5.1*t)
    phase = np.cumsum(TAU*440/SR*np.exp2((course-69)/12), dtype=np.float64)
    throat = np.sin(np.pi*u)**2
    body = np.sin(phase)+(.16+.39*throat)*np.sin(2*phase+.8)
    body += (.09+.16*throat)*np.sin(3*phase+1.2)+.061*np.sin(5*phase-.4)
    # A small second tone above the call bends away as the whale banks.
    body += .125*throat*np.sin(phase*2.003+1.8*np.sin(t*6.3))
    breath = color_noise(t, [(0,0),(80,.16),(280,1),(1130,.17),(4200,0)])
    body += .054*breath
    body *= smooth(u/.21)*smooth((1-u)/.37)*(.9+.1*np.sin(7.8*t))
    s.put("air", at, body, gain, pan)
    s.put("air", at+1.41, body, gain*.29, -.85*pan)


def cloud_tide(s):
    # The first rising fifth belongs to the whale. The horns, then the
    # high voices carry the same interval through the storm and back.
    for call in [
        (-.75,(37,41,41,48,48,45),6.2,1.,-.52),
        (6.3,(57,60,59,55,53),4.9,.57,.53),
        (22.6,(43,48,55,52,50),5,.54,-.49),
        (37.7,(45,50,57,53),6,.49,.57),
        (64.1,(43,50,55,50),5.7,.46,-.53),
        (97.9,(40,45,50,45),5.3,.47,.29),
        (112.3,(52,57,55,43,38),5.2,.67,-.67),
        (124.8,(36,41,41,48,48,45),7.1,1.,.57),
        (132.1,(57,60,59,57,53),5.7,.66,-.51),
        (159.4,(45,50,57,53),6.4,.53,.49),
        (178.4,(41,48,53,52,48),7.8,.79,-.33),
        (186.5,(60,59,55,53),4.8,.56,.31),
    ]:
        sky_call(s, *call)
    for i in range(48):
        t = samples(s.beat*6.5)
        storm = 18 <= i < 31
        wind = color_noise(t, [(0,0),(70,.15),(255,1),(730,.4),(2800,.09),(6100,0)])
        wind *= np.sin(np.pi*t/t[-1])**2*(.76+.24*np.sin(t*6.7))
        s.put("air", 4*i-1.5, wind, .29 if storm else .125, .81*np.sin(i*.7))
    for i, at in enumerate((76.3,88,94.1,101.5,107.2,112,116.5)):
        t = samples(2.67)
        thunder = color_noise(t, [(0,0),(36,.58),(81,1),(189,.28),(341,.09),(700,0)])
        thunder *= smooth(t/.13)*np.exp(-1.98*t)*smooth((t[-1]-t)/.27)
        s.put("air", at, thunder, .63, .51 if i%2 else -.52)


def whale():
    """Where the Sky Remembers · F Lydian · 48 bars of 4/4 at 120 bpm."""
    s = Score(120, 192, 100431, live={
        "lead": (.36,.72), "bass": (.45,.22), "bed": (.35,.91),
        "bells": (.42,.65), "drums": (.44,.32), "air": (.17,.97)})
    chords = {
        "F": (41,48,53,57,60,64,69,72), "G": (31,38,50,55,59,62,67,71),
        "a": (33,40,48,52,57,60,64,69), "C": (36,43,52,55,60,64,67,72),
        "d": (38,45,50,53,57,60,65,69), "e": (40,47,52,55,59,62,67,71),
        "B": (34,41,50,53,58,62,65,70), "A": (33,40,49,52,57,61,64,69),
    }
    keys = dict(zip("CDEFGAXHBcxdefga_", [60,62,64,65,67,69,61,70,71,72,73,74,76,77,79,81,None]))
    call = ["F3c1B2A2", "G3D1G2B2", "c3e1d2A2", "G6E1G1"]
    sections = [
        ("FGaC", call),
        # The stone wings unfurl. Flutes and strings answer the horn.
        ("FGdC", ["A3c1f2e2","d3g1B2G2","F2A1c1d3A1","G4E2_2"]),
        # Pearl cave. Echoes move between the two ends of the harp.
        ("daFG", ["D3A1F2E2","C3G1A3E1","F4B2A2","G5_1G1B1"]),
        ("CaFG", ["c2G1A1e2G2","A3e1c2A2","A2B2c2f2","d5_1B1A1"]),
        # The ladder to the cloud forts crosses a darkened third.
        ("deFG", ["F3A1d3A1","G3B1e3B1","A3c1f3e1","d2B1d1g4"]),
        ("dBGA", ["D2A2d3F1","H3F1d2c2","B2D2G1B1d2","x3A1E2A2"]),
        ("dBFa", ["A3d1f2e2","d2H1A1F2D2","F2c2a2g2","e4A2c2"]),
        # At the eye, the melody falls two octaves and the drums break off.
        ("dBAC", ["a2f1e1d2A2","H2F2D2F2","E2X1E1A2E2","C4_4"]),
        # Dawn at the end of the dive. Choral voices alone answer the call.
        ("FGaC", call),
        ("FGea", ["c3f1e2c2","d3g1B2d2","e4G2B2","c4A2E2"]),
        # A final, broad salute for the long line into the finish.
        ("dGFC", ["A3d1f2A2","B3d1g2e2","c2A1c1f3e1","G4E2G2"]),
        ("FGaC", ["F3c1B2A2","G3d1B2G2","A2c2e2A2","G4_2E1G1"]),
    ]
    bar = 0
    for harmony, lines in sections:
        for i, (name, phrase) in enumerate(zip(harmony, lines, strict=True)):
            at = 4*bar
            chord = chords[name]
            cave = 8 <= bar < 12
            ascent = 16 <= bar < 24
            storm = 20 <= bar < 31
            floating = bar < 2 or cave or 31 <= bar < 36 or bar >= 46
            force = .73 if floating else (1.05 if ascent or storm else .93)
            s.bow("bass", at, chord[0], 3.86, .77, 0, "bass", 2)
            # A choir holds the sky while the bowed inner voices climb.
            for j in (2,3,4):
                s.bow("bed", at, chord[j], 3.8, .49, (j-3)*.34, "choir", 2)
                if not floating:
                    s.bow("bed", at, chord[j+1], 3.77, .32, (3-j)*.25, players=2)
            if not floating:
                for j, k in enumerate((0,1,2,1,3,2,1,2)):
                    s.bow("bass", at+.5*j, chord[k]+12, .39, .45 if j%2 else .59,
                          -.19 if j%2 else .21, players=2, short=True)
            pattern = (1,3,4,6,2,5,7,4) if i%2==0 else (2,4,5,7,6,3,5,4)
            for j,k in enumerate(pattern):
                t = at+.5*j
                s.ring(t, chord[k], .64 if j%2==0 else .49, -.56+.16*j, "harp")
                if cave or ascent or bar in (4,6,13,34,36,40,42):
                    s.ring(t+.25, chord[7-k]+12, .31, .55-.14*j, "harp")
                if cave and j%2==0:
                    s.ring(t+.81, chord[k]+12, .18, .71, "ice")
                    s.ring(t+1.57, chord[k]+12, .113, -.68, "ice")
            offset = 0
            for note, count in zip(phrase[::2], phrase[1::2], strict=True):
                key, length = keys[note], int(count)*.5
                t = at+offset
                if key is not None:
                    if cave:
                        wood_flute(s,t,key,length-.051,.61,-.09)
                        s.ring(t, key+12, .39, .21, "celesta")
                    elif floating:
                        s.bow("lead", t, key, length-.09, .85, -.11, "choir", 3)
                        s.ring(t, key, .51, .26, "harp")
                    else:
                        s.bow("lead", t, key, length-.078, .82, -.1, "brass", 3)
                        s.bow("lead", t, key-12, length-.08, .55, .19, players=2)
                        if i in (1,3) or 38 <= bar < 44:
                            s.bow("lead", t, key, length-.15, .46, .24, "choir", 2)
                    if length>=1.5 and not storm:
                        s.ring(t+.54, key+12, .18, -.49, "glock")
                offset += length
            assert offset == 4
            if not floating:
                for j, beat in enumerate((0,1.5,2,3.5) if storm else (0,1.5,3)):
                    s.hit(at+beat, (0,2,1,2)[j], (.95,.57,.77,.51)[j]*force, (-.05,.31,-.24,.28)[j])
                for j in range(8):
                    s.shimmer(at+.5*j, .32, .046*force if j%2 else .031, -.49 if j%2 else .51)
                if storm or bar in (7,15,19,43):
                    for j in range(6):
                        s.hit(at+2.53+.25*j, 2+j%2, .22+.054*j, -.6+.24*j)
            if bar in (2,4,8,12,16,20,24,28,32,36,40,44):
                s.shimmer(at-2.22, 2.22, .15*force, -.47, True)
                s.shimmer(at, 3.31, .136*force, .47)
            # Cascades move up the frame at the gate and reverse in the eye.
            if bar in (1,3,7,11,15,19,23,26,28,29,30,31,35,39,43,47):
                descent = 27 <= bar < 31
                ripple = [chord[k]+octave for octave in (0,12) for k in (2,3,4,5,6,7)]
                if descent:
                    ripple.reverse()
                for j,k in enumerate(ripple):
                    s.ring(at+2+j*.161, k, .38-.013*j, -.77+.14*j, "harp")
            bar += 1
    assert bar == 48
    cloud_tide(s)
    audio = s.mix(dynamics=[(0,.19),(8,.47),(18,.8),(30,.43),(37,-.39),(46,-.08),
                            (57,.53),(68,.84),(79,.74),(91,1.17),(104,1.26),(117,.58),
                            (124,-.81),(129,-.53),(140,.36),(151,.77),(164,1.03),
                            (174,.64),(185,.14),(192,.19)])
    return splice(audio)


if __name__ == "__main__":
    songs = {"frost": frost, "fjord": fjord, "forest": forest, "falls": falls, "dunes": dunes,
             "meadow": meadow, "lantern": lantern, "whale": whale}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course", choices=songs)
    course = parser.parse_args().course
    export(course, songs[course]())
