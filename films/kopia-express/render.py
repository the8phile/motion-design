"""Render 'Kopia · Express' in English and/or French and make the delivery files.

  python3 render.py            # en + fr
  python3 render.py fr         # one language

For each language: src/build.py writes index.html, HyperFrames renders renders/raw-<lang>.mp4, then ffmpeg makes
renders/kopia-express-<lang>-1080x1920.mp4: H.264 High, TV-range BT.709 yuv420p, crf 16, keyframe every 30 frames
(smooth scrubbing on phones), AAC 256k straight from audio/mix-<lang>.wav, +faststart.
index.html is left in English at the end.
Needs audio/mix-en.wav and audio/mix-fr.wav (audio/make_voiceover.py, then audio/make_audio.py).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
ENV = dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1")
langs = sys.argv[1:] or ["en", "fr"]


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, env=ENV)


try:
    for lang in langs:
        run([sys.executable, "src/build.py", lang])
        raw = f"renders/raw-{lang}.mp4"
        run(["npx", "--yes", "hyperframes@0.8.144", "render", "--quality", "delivery", "--resolution", "portrait",
             "--workers", "4", "--output", raw])
        out = f"renders/kopia-express-{lang}-1080x1920.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", f"audio/mix-{lang}.wav", "-map", "0:v", "-map", "1:a",
             "-vf", "format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-crf", "16", "-preset", "slow",
             "-g", "30", "-keyint_min", "30", "-sc_threshold", "0", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
             "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest",
             "-movflags", "+faststart", out])
        print("wrote", out, flush=True)
finally:
    subprocess.run([sys.executable, "src/build.py", "en"], check=True)
