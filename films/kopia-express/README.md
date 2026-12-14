# Kopia · Express (45 s, 9:16, English + French)

An ad for **KOPIA Express**, the WhatsApp service that makes a document for you. You see a watermarked preview
first and pay with MTN MoMo or Orange Money only if you like it. Built for WhatsApp Status, TikTok and Reels.

The process follows the `saas-motion-video` stages and gates, with `motion-design` QA. It is built in
HyperFrames (one GSAP timeline) and uses the official Kopia brand (`brand/`). Theme: 062 Mascot Agent, adapted.
Kopia's 3D student is the narrator; the voice-over is not lip-synced. Every claim and price is in `facts.md`,
taken from the Kopia bot's own copy.

| Time | Shot | Voice (EN · `am_michael` / FR · `ff_siwis`, Kokoro) |
|---|---|---|
| 0–2.9 s | the shocked student: "CV due tomorrow?" then "No laptop?" | CV due tomorrow… and no laptop? |
| 2.9–4.7 s | "No shop open?": a shutter rolls down, CLOSED | And no shop is open? |
| 4.7–8.55 s | WhatsApp chat: "express" is typed and sent. **Drop:** the bubble becomes the blue frame (KOPIA EXPRESS) | Just type "express" to Kopia on WhatsApp. |
| 8.55–12.2 s | the bot's real Express menu with prices; an iris opens on "3) CV" | We make your document for you, right in the chat. |
| 12.2–15.1 s | the bars of a voice note fly into the lines of a CV (700 FCFA) | Your CV, from a single voice note. |
| 15.1–17.6 s | a text bubble unfolds into a letter (300 FCFA) | A letter, from a simple text. |
| 17.6–21.35 s | a scan bar types up handwritten notes (300 FCFA / page, DOCX + PDF) | Handwritten pages, typed into Word or PDF. |
| 21.35–25.4 s | the defense deck fans out and jumps to the school cover (1 000 FCFA) | Your defense PowerPoint, with your school's cover. |
| 25.4–29.2 s | crooked photos square up into one PDF (from 100 FCFA) | And photos of your pages, as one clean PDF. |
| 29.2–36.3 s | **proof:** the CV under PREVIEW tape. MoMo paid ✓. The music stops, the tape peels off, thumbs up | You see a preview first… and you pay … only if you like it. |
| 36.3–40.6 s | CTA: type "express"; +237 654 359 222 ticks in | Kopia Express. Type "express" on WhatsApp. |
| 40.6–45 s | "EXPRESS" opens like a window onto the end card: logo, number, kopia.online | |

Documents, names (Nadia Ekane, Paul Mbah) and the defense title are illustrations, labelled "Example" / "Exemple".

## Files

- `src/index.src.html`: the composition (13 shots, one timeline), with `{{key}}` placeholders.
- `src/strings.json`: every on-screen word, in English and French.
- `timeline.json`: shot starts, voice cues, the drop and the peel. Picture, voice and music all read it.
- `src/build.py [en|fr]`: writes `index.html`. HyperFrames wants one root page, so both languages use the same file name.
- `audio/make_voiceover.py`: Kokoro voice lines (`audio/vo-en/`, `audio/vo-fr/`). Each line fits its slot.
- `audio/make_audio.py`: synthesised 108 BPM Afro-pop bed and SFX, plus `mix-en.wav` and `mix-fr.wav`.
  The music ducks under the voice; loudness is -14 LUFS, true peak -1.3 dBTP.
- `render.py`: builds, renders and encodes both languages to `renders/kopia-express-{en,fr}-1080x1920.mp4`.
- `assets/avatar/`: the student cut-outs. They are **not in git** while the owner decides whether they may sit in this
  public repo. Current stand-ins are cut from Kopia's own ad: shrug = shocked, crossed = thinking with a book.

## Rebuild

```bash
cd films/kopia-express
python3 audio/make_voiceover.py --models /path/to/kokoro --lang en   # folder with kokoro-v1.0.onnx + voices-v1.0.bin
python3 audio/make_voiceover.py --models /path/to/kokoro --lang fr
python3 audio/make_audio.py
HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 npx --yes hyperframes@0.8.144 check
python3 render.py            # or: python3 render.py fr
```
