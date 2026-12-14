"""Voice-over for 'Kopia Express' (EN + FR) with Kokoro TTS (offline, Apache-2.0 model).

  pip install kokoro-onnx soundfile
  # kokoro-v1.0.onnx + voices-v1.0.bin from
  # https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
  python3 audio/make_voiceover.py --models <folder> --lang en     # writes audio/vo-en/NN.wav + vo-en.json
  python3 audio/make_voiceover.py --models <folder> --lang fr
  python3 audio/make_voiceover.py --models <folder> --lang en --measure   # lengths only, nothing written

Start times come from ../timeline.json (one timeline for both languages). A line is sped up only if it
would overrun its slot (up to MAX_SPEED); the script says so if it still does.
"""
import argparse
import json
import os

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
TIMELINE = json.load(open(os.path.join(HERE, "..", "timeline.json"), encoding="utf-8"))

VOICE = {"en": ("am_michael", "en-us", 1.04), "fr": ("ff_siwis", "fr-fr", 1.06)}
MAX_SPEED = 1.32
# espeak phoneme fixes: "Kopia" as ko-PI-a in both languages, "online" without a nasal French "on"
PHONEME_FIXES = {"fr": {"ɔ̃lˈajn": "ɔnlˈajn"}, "en": {}}


def trim(a, sr, th=0.01):
    idx = np.where(np.abs(a) > th)[0]
    pad = int(0.03 * sr)
    return a[max(0, idx[0] - pad): idx[-1] + pad] if len(idx) else a


def level(a, target_db=-15.0):
    rms = np.sqrt(np.mean(a ** 2))
    a = a * (10 ** (target_db / 20) / max(rms, 1e-6))
    return np.tanh(a * 1.1) / np.tanh(1.1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True)
    ap.add_argument("--lang", default="en", choices=["en", "fr"])
    ap.add_argument("--measure", action="store_true")
    a = ap.parse_args()
    k = Kokoro(os.path.join(a.models, "kokoro-v1.0.onnx"), os.path.join(a.models, "voices-v1.0.bin"))
    voice, lang, base = VOICE[a.lang]
    lines = TIMELINE["vo"]
    out = os.path.join(HERE, f"vo-{a.lang}")
    if not a.measure:
        os.makedirs(out, exist_ok=True)
    meta = []
    for i, ln in enumerate(lines):
        start, text = ln["at"], ln[a.lang]
        end = lines[i + 1]["at"] - 0.12 if i + 1 < len(lines) else TIMELINE["length"] - 0.3
        slot = ln.get("slot", end - start)
        ph = k.tokenizer.phonemize(text, lang=lang)
        for bad, good in PHONEME_FIXES[a.lang].items():
            ph = ph.replace(bad, good)
        speed = base
        while True:
            audio, sr = k.create(ph, voice=voice, speed=speed, is_phonemes=True)
            audio = trim(audio, sr)
            dur = len(audio) / sr
            if a.measure or dur <= slot or speed >= MAX_SPEED:
                break
            speed = min(MAX_SPEED, speed * dur / slot + 0.02)
        name = f"{i + 1:02d}.wav"
        flag = "" if dur <= slot else "  !! overruns its slot"
        print(f"{a.lang} {name} at {start:5.2f}s dur={dur:.2f}s slot={slot:.2f}s speed={speed:.2f}{flag}  {text}")
        if not a.measure:
            sf.write(os.path.join(out, name), level(audio), sr)
            meta.append({"file": f"vo-{a.lang}/{name}", "start": start, "duration": round(dur, 3), "text": text})
    if not a.measure:
        json.dump(meta, open(os.path.join(HERE, f"vo-{a.lang}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
