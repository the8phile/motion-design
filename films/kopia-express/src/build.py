"""Builds index.html from src/index.src.html, in English (default) or French.

  python3 src/build.py        # English
  python3 src/build.py fr     # French (same file name: HyperFrames wants exactly one root index.html)

Every on-screen word lives in src/strings.json; shot and voice timings live in timeline.json
(the same file audio/make_voiceover.py and audio/make_audio.py read), so picture and sound share one clock.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
STRINGS = json.load(open("src/strings.json", encoding="utf-8"))
TIMELINE = json.load(open("timeline.json", encoding="utf-8"))
SRC = open("src/index.src.html", encoding="utf-8").read()

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
for lang, out in ((LANG, "index.html"),):
    S = STRINGS[lang]
    page = SRC.replace("{{strings_json}}", json.dumps(S, ensure_ascii=False))
    page = page.replace("{{timeline_json}}", json.dumps(TIMELINE, ensure_ascii=False))
    for k, v in S.items():
        page = page.replace("{{" + k + "}}", v)
    assert "{{" not in page, "unfilled placeholder in " + out + ": " + page[page.index("{{"):page.index("{{") + 40]
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"{out} ({lang}): {os.path.getsize(out)} bytes")
