"""Music + SFX + mixes for 'Kopia · Express' (45 s), all synthesised: no samples, no licences.

  python3 films/kopia-express/audio/make_audio.py

Writes audio/music.wav, audio/sfx.wav, audio/mix-en.wav and audio/mix-fr.wav
(48 kHz stereo, -14 LUFS, true peak <= -1.3 dBTP). The voice-over comes from audio/vo-{en,fr}.json
(make_voiceover.py); shot times come from ../timeline.json, the same clock the picture uses.

Groove: 108 BPM Afro-pop (log-drum bass, shaker, rim, kalimba), B minor / D major (Bm G D A).
The beat grid is anchored on the drop (7.25 s = the "express" bubble becoming the blue world).
Before the drop: a muffled ticking clock that speeds up (urgency), one beat of silence, then the drop.
The bed stops for the watermark peel (the proof) and comes back on the thumbs-up.
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(FILM, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude", "skills", "saas-motion-video", "tools"))
from warm_sfx import SR, marimba, woodblock, room  # noqa: E402

T = json.load(open(os.path.join(FILM, "timeline.json"), encoding="utf-8"))
SHOT = dict(T["shots"])
LEN = T["length"]
DROP = T["drop"]
PEEL = T["peel"]
BPM = 108
BEAT = 60 / BPM
BAR = 4 * BEAT
END = 44.0                          # final chord
HUSH = (DROP - BEAT * 0.5, DROP)    # half a beat of silence right before the drop
STOP = (PEEL - 0.35, PEEL + 0.85)   # stop-time for the peel; back on the thumbs-up
LIFT = SHOT["cta"]                  # high line from the CTA on
N = int(SR * LEN)
rng = np.random.default_rng(45)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def put(buf, t, sig, gain=1.0):
    i = int(round(t * SR))
    if i >= len(buf) or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def tt(d):
    return np.arange(int(SR * d)) / SR


# ---------------------------------------------------------------- instruments
def kick():
    t = tt(0.4)
    f = 48 + 75 * np.exp(-t * 30)
    return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8))


def logdrum(m, dur=0.5):
    """Amapiano-style log drum: a pitched, gliding, slightly saturated low tom."""
    t = tt(dur)
    f = hz(m) * (1 + 0.6 * np.exp(-t * 40))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return np.tanh(2.2 * s) * np.minimum(1, t / 0.004) * np.exp(-t * 5.5) * 0.55


def rim():
    t = tt(0.08)
    return (bp(rng.standard_normal(len(t)), 1800, 5000) * 0.6 + np.sin(2 * np.pi * 1700 * t)) * np.exp(-t * 70) * 0.35


def shaker(acc):
    t = tt(0.07)
    return hp(rng.standard_normal(len(t)), 6500) * np.minimum(1, t / 0.006) * np.exp(-t * 55) * (0.3 if acc else 0.15)


def clap():
    t = tt(0.25)
    n = bp(rng.standard_normal(len(t)), 1000, 4000)
    e = sum(np.exp(-np.maximum(0, t - d) * 90) * (t >= d) for d in (0, 0.011, 0.022)) * 0.5 + np.exp(-t * 20)
    return n * e * 0.45


def kalimba(m, dur=0.9):
    t = tt(dur)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 28)
    return s * np.minimum(1, t / 0.002) * np.exp(-t * 4.5) * 0.45


def pad(ms, dur):
    t = tt(dur)
    s = sum(np.sin(2 * np.pi * hz(m) * t + k) + 0.3 * np.sin(2 * np.pi * hz(m) * 2.003 * t) for k, m in enumerate(ms))
    e = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.3)
    return lp(s, 1800) * e * 0.06


def thump(g=1.0):
    t = tt(0.3)
    body = np.sin(2 * np.pi * (80 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 18)
    rust = bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 25) * 0.25
    return (body * 0.7 + rust) * g


def whoosh(dur=0.45, lo=300, hi=2600, gain=0.3, rise=False):
    n = int(SR * dur)
    x = bp(rng.standard_normal(n), lo, hi)
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    if rise:
        e = (np.arange(n) / n) ** 2.5
    return x * e * gain


def pop(m=79, g=1.0):
    return room(marimba(hz(m), 0.3, 0.5)) * g


def chime(m1, m2, g=1.0):
    a = np.concatenate([marimba(hz(m1), 0.4), np.zeros(int(SR * 0.09))])
    b = np.pad(marimba(hz(m2), 0.5), (int(SR * 0.09), 0))[: len(a)]
    return room(a + b) * g


def coin():
    t = tt(0.6)
    s = (np.sin(2 * np.pi * 1975 * t) + 0.6 * np.sin(2 * np.pi * 2637 * t) * (t > 0.07)) * np.exp(-t * 7)
    return room(s * np.minimum(1, t / 0.002)) * 0.35


def key():
    return woodblock(1650 + rng.random() * 300, 0.05)


def scratch(dur, density=38, seed=0):
    g = np.random.default_rng(seed)
    n = int(SR * dur)
    base = bp(g.standard_normal(n), 2500, 7000)
    strokes = np.zeros(n)
    k = 0.0
    while k < dur:
        L = 0.03 + g.random() * 0.06
        a, b = int(k * SR), int(min(dur, k + L) * SR)
        strokes[a:b] = np.sin(np.linspace(0, np.pi, b - a)) * (0.5 + 0.5 * g.random())
        k += L + g.random() / density
    return base * strokes * 0.2


def shutter(dur=0.45):
    """Metal shop shutter rolling down: ratchet clicks over a rumbling noise."""
    t = tt(dur)
    rumble = bp(rng.standard_normal(len(t)), 120, 900) * 0.35
    clicks = np.zeros(len(t))
    for c in np.arange(0, dur, 0.028):
        put(clicks, c, woodblock(2400 + rng.random() * 500, 0.03), 0.5)
    return (rumble + clicks) * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.05 + 0.2)


def tape_rip(dur=0.55):
    """Tape peeling off paper: crackly noise getting brighter."""
    t = tt(dur)
    n = rng.standard_normal(len(t))
    crackle = (rng.random(len(t)) < 0.06) * rng.standard_normal(len(t)) * 2.5
    x = bp(n * 0.5 + crackle, 900, 7000)
    return x * (0.25 + 0.75 * t / dur) * np.minimum(1, (dur - t) / 0.04) * 0.3


def tape_lay(dur=0.4):
    t = tt(dur)
    return bp(rng.standard_normal(len(t)), 600, 4000) * np.sin(np.pi * t / dur) ** 1.5 * 0.18


def scanner(dur, steps=8):
    t = tt(dur)
    hum = (np.sin(2 * np.pi * 220 * t) + 0.5 * np.sin(2 * np.pi * 440 * t)) * 0.05
    hum = hum * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.05)
    for k in range(steps):
        put(hum, k * dur / steps, woodblock(1300, 0.04), 0.25)
    return hum


def paper(dur=0.25, seed=0):
    g = np.random.default_rng(seed)
    t = tt(dur)
    return bp(g.standard_normal(len(t)), 1200, 6000) * np.exp(-t * 14) * 0.25


# ---------------------------------------------------------------- music
CHORDS = [[59, 62, 66], [55, 59, 62], [50, 54, 57], [57, 61, 64]]   # Bm G D A
ROOTS = [47, 43, 38, 45]
music = np.zeros(N)
drums = np.zeros(N)


def bar_of(t):
    return int(np.floor((t - DROP) / BAR + 1e-9))


def in_stop(t):
    return STOP[0] <= t < STOP[1] or HUSH[0] <= t < HUSH[1] or t >= END


first_bar = bar_of(0.0)
last_bar = bar_of(LEN)
for b in range(first_bar, last_bar + 1):
    t0 = DROP + b * BAR
    ch, root = CHORDS[b % 4], ROOTS[b % 4]
    for k in range(16):                     # 16ths
        ts = t0 + k * BEAT / 4
        if ts < 0 or in_stop(ts):
            continue
        if ts < DROP:
            # the hook: a ticking clock (woodblock), 8ths, then 16ths in the last bar; muffled kalimba under it
            if (k % 2 == 0) or ts >= DROP - BAR:
                put(drums, ts, woodblock(1250 if k % 4 == 0 else 1000), 0.08 + 0.10 * (ts / DROP))
            if k % 4 == 0 and ts > SHOT["chat"] - 0.2:
                put(drums, ts, kick(), 0.35)
            if k % 2 == 0:
                arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
                put(music, ts, kalimba(arp[(k // 2) % 4]), 0.35)
            continue
        put(drums, ts, shaker(k % 4 == 2))
        if k % 4 == 0:
            put(drums, ts, kick(), 0.85)
        if k in (4, 12):
            put(drums, ts, clap(), 0.7)
        if k in (3, 7, 11, 14):
            put(drums, ts, rim(), 0.6)
        if k in (0, 3, 6, 10, 13):           # log-drum pattern
            put(music, ts, logdrum(root + (12 if k == 13 else 0), 0.45), 0.8)
        if k % 2 == 0:
            arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
            put(music, ts, kalimba(arp[(k // 2) % 4]), 0.4)
        if k == 0:
            d = min(BAR, max(0.0, (STOP[0] if t0 < STOP[0] else END) - ts))
            if d > 0.3:
                put(music, ts, pad([m + 12 for m in ch], d), 1.0)
    if t0 >= LIFT - BAR:                     # CTA lift: a high marimba line
        for k, m in ((0, 78), (3, 81), (6, 83), (10, 81), (12, 86)):
            ts = t0 + k * BEAT / 4
            if ts >= LIFT and not in_stop(ts):
                put(music, ts, marimba(hz(m), 0.5, 0.4), 0.16)

# before the drop the bed is low-passed (muffled); it opens on the drop
cut = int(DROP * SR)
music[:cut] = lp(music[:cut], 1300, 4) * 1.2
# riser into the drop, then the drop hit
put(drums, DROP - BAR, whoosh(BAR - BEAT * 0.5, 400, 6000, 0.14, rise=True))
put(drums, DROP, kick(), 1.1)
for m in (59, 62, 66, 71, 74):
    put(music, DROP, marimba(hz(m), 1.2, 0.35), 0.2)
# back after the peel: kick + chord on the thumbs-up
put(drums, STOP[1], kick(), 1.0)
for m in (62, 66, 69, 74):
    put(music, STOP[1], marimba(hz(m), 0.9, 0.35), 0.18)
# final chord, ringing out
for m in (50, 62, 66, 69, 74):
    put(music, END, marimba(hz(m), 1.6, 0.25), 0.22)
put(music, END, pad([62, 66, 69, 74], LEN - END), 1.4)
put(drums, END, kick(), 1.0)

# ---------------------------------------------------------------- SFX, on the picture's times
sfx = np.zeros(N)
S = SHOT
put(sfx, 0.05, whoosh(0.5, 200, 1600, 0.16))                              # student rises
put(sfx, 0.25, thump(0.5)); put(sfx, 0.62, thump(0.6))                   # word slams
put(sfx, 1.55, whoosh(0.3, 600, 4000, 0.12))                              # words swap
put(sfx, 1.85, pop(74, 0.5))                                              # laptop icon
put(sfx, 2.12, whoosh(0.25, 1500, 6000, 0.14))                            # red slash
put(sfx, S["shop"], pop(71, 0.6))                                         # pose pop
put(sfx, S["shop"] + 0.0, whoosh(0.4, 250, 2000, 0.12))                   # shop slides in
put(sfx, S["shop"] + 0.2, shutter(0.45), 0.45)                            # shutter rolls down
put(sfx, S["shop"] + 0.65, thump(0.8))                                    # shutter lands
put(sfx, S["shop"] + 0.85, woodblock(520, 0.15), 0.6)                     # CLOSED sign swings
st = S["chat"] - 0.32
put(sfx, st, whoosh(0.35, 400, 3500, 0.18))                               # strips close
put(sfx, S["chat"] + 0.05, whoosh(0.4, 400, 3500, 0.16))                  # strips open on the chat
put(sfx, S["chat"] + 0.3, pop(78, 0.35))                                  # "just type"
for i in range(len("express")):                                           # typing (0.14 s a letter)
    put(sfx, S["chat"] + 0.75 + i * 0.14, key(), 0.18)
send = DROP - 0.3
put(sfx, send - 0.04, woodblock(900, 0.08), 0.5)                          # send tapped
put(sfx, send, whoosh(0.25, 800, 5000, 0.12))                             # bubble sent
put(sfx, DROP, whoosh(0.5, 200, 3000, 0.22))                              # bubble floods the frame
put(sfx, DROP + 0.5, thump(0.7))                                          # EXPRESS tag lands
put(sfx, S["menu"] - 0.2, whoosh(0.5, 250, 2200, 0.16))                   # chat slides up, menu down
for i in range(6):                                                        # menu lines
    put(sfx, S["menu"] + 0.3 + i * 0.22, woodblock(1400 + i * 60, 0.06), 0.14)
put(sfx, S["menu"] + 0.4, whoosh(0.45, 200, 1500, 0.1))                   # student in
put(sfx, S["cv"] - 0.95, pop(83, 0.4))                                    # "3) CV" highlighted
put(sfx, S["cv"] - 0.3, whoosh(0.55, 300, 3000, 0.18))                    # iris
c = S["cv"]
put(sfx, c + 0.2, pop(76, 0.5))                                           # voice note
put(sfx, c + 0.35, whoosh(0.35, 2000, 7000, 0.06, rise=True))             # bars stand up
put(sfx, c + 0.9, whoosh(0.8, 1200, 6000, 0.1))                           # bars fly into the CV
put(sfx, c + 1.75, chime(79, 83, 0.35))                                   # 700 FCFA
c = S["letter"]
put(sfx, c + 0.1, whoosh(0.35, 400, 3000, 0.12))                          # text bubble
put(sfx, c + 0.65, paper(0.35, 1))                                        # bubble folds
put(sfx, c + 0.75, paper(0.5, 2))                                         # letter unfolds
put(sfx, c + 1.25, chime(79, 83, 0.3))                                    # 300 FCFA
put(sfx, c + 1.35, scratch(0.5, seed=3), 0.9)                             # signature
put(sfx, S["hand"] - 0.32, paper(0.35, 4))                                # letter folds away
c = S["hand"]
put(sfx, c + 0.1, thump(0.4)); put(sfx, c + 0.1, paper(0.3, 5))           # photo lands
put(sfx, c + 0.8, scanner(1.6), 0.55)                                     # scan, 8 steps
put(sfx, c + 2.45, chime(79, 83, 0.3))                                    # 300 FCFA / page
put(sfx, c + 2.6, pop(76, 0.3)); put(sfx, c + 2.72, pop(79, 0.3))         # DOCX, PDF
c = S["deck"]
for i in range(4):                                                        # slides fan out
    put(sfx, c + 0.25 + i * 0.09, whoosh(0.3, 600, 4000, 0.07))
put(sfx, c + 1.55, whoosh(0.5, 200, 2500, 0.18))                          # scale jump
put(sfx, c + 1.9, thump(0.6))
put(sfx, c + 2.15, chime(79, 83, 0.3))                                    # 1 000 FCFA
put(sfx, S["scan"] - 0.35, whoosh(0.35, 300, 2500, 0.14))                 # match cut
c = S["scan"]
for i in range(3):                                                        # photos drop
    put(sfx, c + 0.6 + i * 0.25, paper(0.25, 6 + i))
put(sfx, c + 1.55, paper(0.4, 9)); put(sfx, c + 1.7, paper(0.3, 10))      # pages squared up
put(sfx, c + 2.2, thump(0.7))                                             # PDF stamp
put(sfx, c + 2.4, chime(79, 83, 0.3))                                     # from 100 FCFA
put(sfx, S["proof"] - 0.42, whoosh(0.5, 200, 5000, 0.22, rise=True))      # speed ramp
c = S["proof"]
put(sfx, c, whoosh(0.5, 200, 2500, 0.16))                                 # CV slides in
put(sfx, c + 0.45, tape_lay(0.4))                                         # watermark tape laid
put(sfx, c + 1.1, chime(76, 83, 0.35))                                    # Kopia: preview
put(sfx, PEEL - 1.2, pop(79, 0.4)); put(sfx, PEEL - 1.15, coin())         # MoMo paid
put(sfx, PEEL, tape_rip(0.55))                                            # the peel
put(sfx, PEEL + 0.5, whoosh(0.4, 600, 5000, 0.14))                        # tape flies off
put(sfx, PEEL + 0.75, room(marimba(hz(95), 0.4, 0.6)), 0.12)              # glint
put(sfx, PEEL + 0.85, pop(79, 0.5))                                       # thumbs up
put(sfx, PEEL + 1.0, chime(83, 86, 0.35))                                 # clean CV sent
c = S["cta"]
put(sfx, c - 0.25, whoosh(0.45, 300, 4000, 0.2))                          # blue slides in
put(sfx, c, pop(81, 0.5))                                                 # wink
for i in range(len("+237 654 359 222")):                                  # number ticks in
    put(sfx, c + 0.7 + i * 0.055, woodblock(1500 + (i % 4) * 90, 0.05), 0.1)
put(sfx, c + 1.6, whoosh(0.35, 400, 3000, 0.1))                           # chat bar
for i in range(len("express")):
    put(sfx, c + 2.0 + i * 0.12, key(), 0.16)
c = S["end"]
put(sfx, c - 0.1, whoosh(0.8, 150, 2500, 0.22, rise=True))                # EXPRESS opens like a window
put(sfx, c + 0.5, chime(78, 86, 0.3))                                     # logo
put(sfx, c + 0.9, thump(0.4))                                             # tag
put(sfx, c + 0.7, whoosh(0.45, 200, 1500, 0.1))                           # student waves in

# ---------------------------------------------------------------- mix


def stereo(x, pan=0.0):
    return np.stack([x * np.sqrt(0.5 * (1 - pan)), x * np.sqrt(0.5 * (1 + pan))], 1)


fade = int(SR * 0.5)
for buf in (music, drums, sfx):
    buf[-fade:] *= np.linspace(1, 0, fade)
music_st = stereo(room(music, 0.12)[:N], -0.1) + stereo(drums, 0.1)
sfx_st = stereo(sfx)


def write(path, x):
    from scipy.io import wavfile
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    wavfile.write(path, SR, (x * 32767).astype(np.int16))


write(os.path.join(HERE, "music.wav"), music_st)
write(os.path.join(HERE, "sfx.wav"), sfx_st)

import soundfile as sf  # noqa: E402
from scipy.signal import resample_poly  # noqa: E402

for lang in ("en", "fr"):
    meta = os.path.join(HERE, f"vo-{lang}.json")
    vo = np.zeros(N)
    duck = np.zeros(N)
    tl = np.arange(N) / SR
    for line in json.load(open(meta, encoding="utf-8")):
        x, sr = sf.read(os.path.join(HERE, line["file"]))
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            g = np.gcd(SR, sr)
            x = resample_poly(x, SR // g, sr // g)
        put(vo, line["start"], x)
        a, b = line["start"], line["start"] + line["duration"]
        duck = np.maximum(duck, np.interp(tl, [a - 0.12, a, b, b + 0.25], [0, 1, 1, 0], left=0, right=0))
    music_gain = 10 ** (-10 * duck / 20)
    sfx_gain = 10 ** (-4 * duck / 20)
    mix = music_st * 0.75 * music_gain[:, None] + sfx_st * 0.85 * sfx_gain[:, None] + stereo(vo) * 1.2
    pre = os.path.join(HERE, f"mix_pre-{lang}.wav")
    write(pre, mix)
    # two-pass loudnorm to -14 LUFS / -1.3 dBTP
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1.3:LRA=11:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    m = json.loads(p1[p1.rindex("{"): p1.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.3:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", af, "-ar", str(SR), os.path.join(HERE, f"mix-{lang}.wav")], check=True)
    os.remove(pre)
    print(f"mix-{lang}.wav")
print("wrote music.wav, sfx.wav")
