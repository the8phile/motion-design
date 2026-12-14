---
workflow: general-video
format: 1080x1920
duration: 45s
audio: voice                   # voice-over (EN and FR) + original music bed + warm SFX
loop: false
theme: "062 Mascot Agent (adapted: warm paper + dot grid, the 3D student as narrator); chosen at the theme gate over 089 and 055"
---

# Kopia — Express ("See it first")

Asked by the owner on 2026-12-14: "make another video to ads our services". Choices made at the brief:
**KOPIA Express focus · English and French · 45 s · voice + music · end on WhatsApp + kopia.online.**

**One message:** We make your document on WhatsApp. You see it first, and pay only if you like it.
(FR: On fait votre document sur WhatsApp. Vous voyez d'abord, vous payez seulement s'il vous plaît.)

**Audience & channel:** students on Cameroonian campuses (anglophone and francophone), on phones.
WhatsApp Status first, then TikTok and Reels. Sound on for Status, often muted on Reels, so every
spoken line also lands as on-screen words.

**Truth source:** the live bot code in kopia-backend (see `facts.md`). Nothing else.

**Proof moment:** a watermarked preview of the student's document, then MoMo payment, then the
watermark comes off and the clean file arrives. "See it first. Pay only if you like it."

**Narrator:** the owner's own 3D student character (the poses supplied on 2026-12-14, same character
as the owner's 50 s print ad). He reacts and points; the voice is a narrator, no lip-sync.

**Components**
| Component | Real or imaginary | Notes |
|---|---|---|
| WhatsApp chat with Kopia (bubbles, the Express menu) | real copy, rebuilt | menu wording copied from the bot (`express_menu`), no phone frame (the first ad already used a phone) |
| The 5 Express documents (CV, letter, typed notes, defense slides, scanned PDF) | imaginary examples | labelled "Example" / "Exemple", fictional names |
| Watermarked preview → payment → clean file | real flow, rebuilt | watermark text "PREVIEW" / "APERÇU" |
| MTN MoMo / Orange Money | real payment methods | names only, no copied logos |
| 3D student | owner's asset | needs the files as attachments; rights to be confirmed |
| KOPIA logo | real | official files in `assets/brand/` |

**Brand:** official logo files (`assets/brand/`), KOPIA Blue #0D5EF4 (the one accent), Red #EF2F3C (logo
offset, rare alert), White, Navy #0B1B3A; Poppins Bold headlines, Inter for chat UI.

**Do / Don't:** no em or en dashes in copy; no invented speed, AI claims or numbers; prices only from
`facts.md` and confirmed by the owner; "FCFA" as in the bot.

**Deliverables:** `renders/kopia-express-en-1080x1920.mp4` and `renders/kopia-express-fr-1080x1920.mp4`
(-14 LUFS, TV-range BT.709, keyframe every 1 s, under 60 s for WhatsApp Status).
