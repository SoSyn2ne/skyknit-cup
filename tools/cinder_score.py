"""Compose the original Fireflight loop for Lava Kingdom.

Run with Python + NumPy and FFmpeg (libvorbis) on PATH. The synthesizer uses
no samples or MIDI files. Every envelope, room reflection, and pickup wraps
on the exact 48-bar boundary. No playback device is opened.
"""
import os
from pathlib import Path
import subprocess
from functools import lru_cache

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "godot/art/cinder/fireflight.ogg"
SR, BPM = 48000, 128
BAR = 4 * 60 / BPM
LENGTH = round(48 * BAR * SR)
TAU = 2 * np.pi
rand = np.random.default_rng(57721)

# Bass note and voicing, low to high. The bII appears only inside the bones.
chords = {
    "d": (38, 50, 57, 62, 65, 69),
    "b": (34, 53, 58, 62, 65, 70),
    "f": (41, 48, 57, 60, 65, 69),
    "c": (36, 48, 55, 60, 64, 67),
    "g": (31, 50, 55, 58, 62, 67),
    "a": (33, 52, 57, 61, 64, 69),
    "e": (39, 51, 55, 58, 63, 67),
}
harmony = "ddbf cgba  dfcg bcdd cbga  ddbc dfga  gebf geba  bcdf gdba dcba".replace(" ", "")

# A duration is counted in eighths. Uppercase pitches are in octave 4,
# lowercase in octave 5. B = Bb, X = C#, H = Eb. Phrases join across bars.
pitches = dict(zip("CXDEHFGABcxdehfgab_", [60,61,62,64,63,65,67,69,70,72,73,74,76,75,77,79,81,82,None]))
melody = [
    # Gatehouse, a fifth answered by a rising third.
    "D3A3F1G1","A5_1G1F1","D3F1B3A1","A3G1F2_2",
    "G3E1C2E2","D4_1D1F1G1","B3A1G2F2","E5X1D1E1",
    # Stone steps, then a slow inhalation before the crater.
    "F2D1F1A3c1","d3c1A4","G3E1G2c2","B4A2G2",
    "F3G1B3c1","e3d1c2G2","A6_2","_2D1E1F2A2",
    "c3G1E2G2","B4d3c1","B2A2G2D2","E4_1A1B1x1",
    # Over the lip, full strings.
    "d3A1d3e1","f3e1d4","B3d1f3d1","e3d1c2G2",
    "A3F1A2c2","d4c2A2","B3A1G2B2","A6_2",
    # Through the ribs. The old motif is played by glass and voice.
    "_2D2G3A1","B6G2","F3B1A2F2","C4_4",
    "G3A1B2d2","h3d1B2G2","F4B3A1","E4_1E1F1G1",
    # Return over the river, a final call leading back to the downbeat.
    "B3F1B2d2","c3G1c2e2","d4A2F2","A6G1F1",
    "G3D1G2B2","A3F1D2A2","B3d1f2d2","e4x2A2",
    "d3A1d3e1","c4G2E2","F3D1B3A1","E4_1X1E1A1",
]


def samples(seconds):
    return np.arange(round(SR * seconds), dtype=np.float32) / SR


def smooth(t):
    x = np.clip(t, 0, 1)
    return x*x*(3 - 2*x)


def bus():
    return np.zeros((LENGTH, 2), dtype=np.float32)


def add(track, start, audio, gain, pan=0.0):
    start = round(start * SR) % LENGTH
    split = min(LENGTH - start, len(audio))
    for channel, angle in enumerate((1-pan, 1+pan)):
        level = gain * np.sqrt(angle * .5)
        track[start:start+split, channel] += audio[:split] * level
        if split < len(audio):
            track[:len(audio)-split, channel] += audio[split:] * level


def rms(sig):
    return np.sqrt(np.mean(sig * sig))


def color_noise(t, curve):
    bins = np.fft.rfftfreq(len(t), 1/SR)
    white = rand.standard_normal(len(t), dtype=np.float32)
    amp = np.interp(bins, *zip(*curve))
    sound = np.fft.irfft(np.fft.rfft(white) * amp, len(t)).astype("f")
    return sound / rms(sound)


@lru_cache(None)
def table(voice, midi):
    # Acoustical resonances of a bowed string, a brass bell, and an 'ah'
    # vowel. Precompute band-limited 2048-sample cycles per note.
    f0 = 440 * 2**((midi-69)/12)
    n = np.arange(1, 1+min(72, int(15300/f0)))
    freq = n * f0
    def formant(center, width):
        return np.exp(-.5*((freq-center)/width)**2)
    spectrum = {
        "brass": (1+.45*formant(620,250)+.79*formant(1470,440)) * np.exp(-freq/2700)/n**.97,
        "bow": (.64+formant(480,153)+1.26*formant(1190,366)+1.7*formant(2380,790)) * np.exp(-freq/6200)/n**.98,
        "choir": (.07+formant(670,130)+.58*formant(1190,168)+.16*formant(2600,280)) * np.exp(-freq/3000)/n**.86,
        "bass": np.exp(-freq/340)/n**1.48,
    }[voice]
    phase = .61*n + .87*np.sin(n*1.59)
    waves = np.zeros(1025, dtype="complex64")
    waves[n] = spectrum*np.exp(1j*phase)
    wave = np.fft.irfft(waves).astype("f")
    wave *= .45/rms(wave)
    return np.append(wave, wave[0])


def ensemble(track, at, key, duration, level, pan, voice, players, short=False):
    freq = 440 * 2**((key-69)/12)
    wave = table(voice, key)
    attack, release, vibrato = {
        "bow": (.086,.19,.0044), "choir": (.24,.35,.0032),
        "brass": (.065,.165,.0029), "bass": (.021,.099,.0007)
    }[voice]
    if short:
        attack, release = .018, .098
    t = samples(duration+release)
    env = smooth(t/attack)*smooth((duration+release-t)/release)
    if short:
        env *= np.exp(-t*7.1)
    else:
        env *= .95 - .09*np.cos(t * 6.2) + .13*smooth((duration-t)/.45)
    for i in range(players):
        seat = (2*i+1)/players - 1
        pitch = freq * (1 + .0075*seat + rand.normal(0,.00089))
        wobble = TAU*rand.uniform(4.6,5.65)
        bend = np.sin(t*wobble + rand.uniform(0,TAU))*vibrato/wobble
        phase = (t + bend*smooth(t/.36) + .00034*np.exp(-35*t))*pitch
        pos = ((phase + rand.random())*2048) % 2048
        ix = pos.astype(np.int32)
        tone = wave[ix] + (pos-ix)*(wave[ix+1]-wave[ix])
        at_s = at + .013*seat + rand.normal(0,.005)
        add(track, at_s, tone*env, level/np.sqrt(players), pan + seat*.58)


def chime(track, at, key, level, pan, glass=False):
    freq = 440 * 2**((key-69)/12)
    t = samples(2.52 if glass else .72)
    out = np.zeros_like(t)
    for i, ratio in enumerate((1,2.004,3.01,4.047,5.065,6.08,7.13)):
        if freq*ratio > 15000: break
        decay = (1.9 if glass else 7.1)*(1+i*.48)
        out += np.sin(TAU*t*freq*ratio)*np.exp(-t*decay)*(1/(1+i*.72))
    if glass:
        out += .16*np.sin(TAU*t*freq*2.712)*np.exp(-t*2.7)
    add(track, at, out*smooth(t/.0027)*smooth((t[-1]-t)/.017), level, pan)


@lru_cache(None)
def drum(key, variant):
    base = [55,86,128,188][key] * (1+.014*variant)
    t = samples([1.2,.92,.65,.43][key])
    skin = np.zeros_like(t)
    for i, partial in enumerate((1,1.59,2.16,2.64,3.14,4.33)):
        glide = .011*np.exp(-t*64) + .02*np.exp(-t*12)
        decay = (4.1 + 1.8*key) * (1+.53*i)
        skin += np.sin(TAU*(t-glide)*partial*base + i*.86)*np.exp(-t*decay)/(1+.85*i)
    click = color_noise(t, [(0,0),(200,.13),(620,.88),(2200,1),(7900,.05),(13000,0)])
    stick = (.46+.09*key)*click*np.exp(-t*(70-13*key))
    if key == 3:
        stick += .33*click*np.exp(-t*16)
    return np.tanh(1.4*(skin+stick))*smooth(t/.0017)*smooth((t[-1]-t)/.03)


def strike(at, kind, gain, pan):
    add(rhythm, at+rand.normal(0,.005), drum(kind,int(rand.integers(-2,3))),
        gain*rand.uniform(.95,1.05), pan)


def air(at, duration, accent, pan, swell=False):
    t = samples(duration)
    hat = color_noise(t, [(0,0),(330,.01),(900,.18),(5100,.87),(8200,1),(12300,.32),(15700,0)])
    env = smooth(t/.005)*np.exp(-5*t/duration)*smooth((duration-t)/.01)
    if swell: env = env[::-1].copy()
    add(rhythm, at, hat*env, accent, pan)


# Shape each section independently; a bar lasts 1.875 s.
def arrange():
    intensity = [
        .74,.62,.71,.66, .69,.70,.83,.87,
        .87,.77,.77,.85, .91,.92,.81,.68, .71,.78,.90,.99,
        1,.94,.96,.96, .93,.93,.95,.74,
        .30,.34,.40,.44, .49,.54,.67,.75,
        .97,.95,1,.89, .89,.84,.96,1, 1,.87,.78,.67,
    ]
    pulse = BAR/8
    for bar, (letter, phrase, force) in enumerate(zip(harmony, melody, intensity, strict=True)):
        at = bar * BAR
        chord = chords[letter]
        bass = chord[0]
        in_bones = 28 <= bar < 36
        soaring = 20 <= bar < 27 or 36 <= bar < 46
        cadence = bar in (7,15,19,27,35,43,47)
        # Long bows breathe across changes; alternating seating keeps space in the centre.
        for i, note in enumerate(chord[1:5]):
            ensemble(strings, at-.047, note, BAR-.027, (.29+force*.27)*[1,.88,.68,.76][i],
                     [-.23,.27,-.32,.29][i],"bow",3)
        if in_bones or soaring or bar in (15,16,17,18,19):
            for i,note in enumerate(chord[3:]):
                ensemble(strings,at-.02,note,BAR,.34 if in_bones else .22,
                         (i-1)*.33,"choir",3)
        ensemble(low,at,bass,BAR-.104,.36+.15*force,0,"bass",1)
        # 3+3+2 cello gallop, with a moving upper part on the offbeats.
        for step in range(8):
            if step in (0,3,6) or not in_bones:
                key = (bass+12 if step in (0,3,6) else chord[1+(step%3)])
                ensemble(low,at+step*pulse,key,.144,force*(1.16 if step in (0,3,6) else .65),
                         -.29 if step%2 else .18,"bow",2,True)
            k = ((0,2,3,1,3,4,3,2) if bar%2==0 else (1,2,4,3,2,3,4,3))[step] + 1
            if not in_bones or step in (0,3,4,6):
                chime(glint,at+pulse*step+rand.normal(0,.005),chord[k]+12,
                      (.19+.09*force)*(1 if step in (0,3,6) else .64),.43 if step%2 else -.38)
            if intensity[bar] > .85 and step in (1,4,7):
                chime(glint,at+pulse*(step+.5),chord[4]+12,.093,-.35)
        # The main line changes register or instrument as each landmark passes.
        start = 0
        for pitch, count in zip(phrase[::2],phrase[1::2],strict=True):
            n = int(count)
            key = pitches[pitch]
            if key is not None:
                moment = at + start*pulse
                d = pulse*n
                tone = .60+.43*force + (.11 if n >= 3 else -.07)
                if in_bones:
                    chime(glint,moment,key+12,.75,-.19,True)
                    ensemble(theme,moment-.04,key,d,.55,.21,"choir",3)
                    ensemble(theme,moment,key-12,d-.08,.57,-.14,"bow",2)
                else:
                    ensemble(theme,moment-.026,key,d-.079,tone,.05,"brass",3)
                    ensemble(theme,moment-.029,key-12,d-.055,tone*.65,-.16,"bow",3)
                    if soaring or 12 <= bar <= 14:
                        ensemble(theme,moment-.036,key+12,d-.052,tone*.46,.21,"bow",3)
                    if n >= 3 and start == 0:
                        chime(glint,moment,key+12,tone*.41,.32,True)
            start += n
        assert start == 8
        # Large and small skins answer one another, with open gaps in the breaks.
        beat = pulse/2
        if bar not in (15,28,29,31):
            for hit in ((0,6,10) if bar%2==0 else (0,3,6,11)):
                if not (cadence and hit>7):
                    strike(at+beat*hit,0,force*(1.12 if hit==0 else .74),.02)
            for hit in (4,12):
                strike(at+beat*hit,3,.51*force,.25)
                strike(at+beat*hit-.023,1,force*.71,-.28)
            for hit in ((2,7,9,14) if bar%2 else (3,8,11,14)):
                strike(at+beat*hit,2 if hit%2 else 1,force*.43,-.46 if hit%2 else .54)
        if cadence or bar in (11,17,33,41):
            for k,hit in enumerate((8,10,11,12,13,14,14.5,15)):
                strike(at+beat*hit,[1,2,1,3,2,1,3,0][k],(.39+.044*k)*force,.38-k*.11)
        if bar in (0,4,8,12,16,20,24,28,32,36,40,44):
            air(at,2.79,.25*force,-.43)
            air(at+.016,2.64,.23*force,.52)
            strike(at,1,.87*force,-.21)
            if bar in (0,8,20,28,36,44):
                air(at-1.6,1.6,.26,.25,True)
                air(at-1.45,1.45,.18,-.38,True)
        if not in_bones:
            for step in range(8):
                air(at+pulse*step,.11 if step%2==0 else .22,
                    force*(.040 if step%2 else .023), .49 if step%2 else -.43)


def room(dry, send):
    # Overlap-add a seeded hall impulse. Wrap the last block into bar one.
    block = SR*3
    t = samples(block/SR)
    for ch in range(2):
        ir = color_noise(t, [(0,0),(120,.06),(400,.81),(1800,1),(5200,.52),(11500,0)])
        ir *= np.exp(-3.4*t) * smooth((t-.034)/.06)
        ir *= .29/np.linalg.norm(ir)
        for delay, scale in ((.029,.24),(.061,-.18),(.104,.17),(.171,.09),(.352,.12),(.702,.052)):
            ir[round((delay + rand.uniform(-.005,.005))*SR)] += scale
        response = np.fft.rfft(ir, block*2)
        for pos in range(0,LENGTH,block):
            src = send[pos:pos+block,ch]
            wet = np.fft.irfft(np.fft.rfft(src, block*2)*response, block*2)
            dry[pos:pos+block,ch] += wet[:block]
            following = (pos+block)%LENGTH
            dry[following:following+block,ch] += wet[block:]


def dynamics(track):
    # Lean into the drop, reveal more air in the fossil chamber, then build
    # the homecoming. Interpolate over the bar line to keep the loop seamless.
    swells = {
        0:-1.5, 3:-3, 7:-1, 10:-1.5, 13:0, 15:-2, 17:-1, 20:1.5,
        24:1, 27:0, 28:-4.4, 30:-5, 33:-3.5, 35:-1, 36:1, 40:0,
        43:1, 45:1.8, 47:-1, 48:-1.5,
    }
    for (bar,a), (end,b) in zip(swells.items(), list(swells.items())[1:]):
        i, j = round(bar*BAR*SR), round(end*BAR*SR)
        gain = a + (b-a)*smooth(np.arange(j-i,dtype=np.float32)/(j-i))
        track[i:j] *= (10**(gain/20))[:,None]


def mix():
    stems = [(theme,-19.5,.90), (low,-21.8,.21), (strings,-21.9,1.20),
             (glint,-26.9,1.10), (rhythm,-22.1,.46)]
    dry, send = bus(), bus()
    for sig, db, level in stems:
        sig *= 10**(db/20)/rms(sig)
        dry += sig
        send += level * sig
    room(dry, send)
    dynamics(dry)
    side = .18*(dry[:,0]-dry[:,1])
    dry[:,0] += side
    dry[:,1] -= side
    dry -= dry.mean(axis=0)
    dry *= .133/rms(dry)
    # Soft headroom for the skins, well below digital full scale.
    return .791*np.tanh(dry/.791)


def render():
    arrange()
    data = mix()
    assert np.isfinite(data).all() and len(data) == 4320000
    assert np.max(np.abs(data[0]-data[-1])) < .08
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    build = subprocess.run([
        "ffmpeg","-nostdin","-loglevel","error","-threads","1","-filter_threads","1","-y",
        "-f","f32le","-ac","2","-ar",str(SR),"-i","pipe:0",
        "-map_metadata","-1","-c:a","libvorbis","-q:a","5","-flags:a","+bitexact",
        "-fflags","+bitexact","-f","ogg","pipe:1"],
        check=True, input=memoryview(data), stdout=subprocess.PIPE,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0))
    OUTPUT.write_bytes(build.stdout)
    print(f"Fireflight    {len(data)/SR:.3f} s    {BPM} bpm    {len(build.stdout)} bytes")


if __name__ == "__main__":
    theme, low, strings, glint, rhythm = (bus() for _ in range(5))
    render()
