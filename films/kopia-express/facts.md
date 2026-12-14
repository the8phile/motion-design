# Facts used on screen and in the voice-over

Source: the live bot code in `the8phile/kopia-backend` (main at 81d621c, 2026-12-12), read on 2026-12-14.
Prices are the **default** fees in the code; the admin can change them on the Fees card. The owner confirmed
the four Express prices on 2026-12-14. If a fee changes later, change `src/strings.json` and re-render.

| Claim | Where it comes from |
|---|---|
| KOPIA Express: "we make your document here on WhatsApp" | `app/services/messages.py` `express_menu` |
| "You see a preview first and pay only if you like it" | `express_menu` (EN), "Vous voyez d'abord un aperçu et ne payez que s'il vous plaît" (FR) |
| Reached by typing `express`, or menu 8 "KOPIA Express (documents made for you, no shop needed)" | `menu_express`; CLAUDE.md (the word `express` from anywhere) |
| No shop needed (storeless) | `menu_express`; CLAUDE.md "documents made for a client on WhatsApp with no shop" |
| 1) Photo or handwriting to Word/PDF, 300 FCFA a page (prices confirmed by the owner, 2026-12-14), up to 4 pages | `express_menu`, `usage_fees.EXPRESS_SAISIE_FEE` default 300, CLAUDE.md `EXPRESS_MAX_PHOTOS` 4 |
| 2) Letter from your text or voice note, 300 FCFA (prices confirmed by the owner, 2026-12-14) | `express_menu`, `EXPRESS_LETTER_FEE` default 300 |
| 3) CV, 700 FCFA (prices confirmed by the owner, 2026-12-14); "tell me everything in one voice note", answer questions, or send your old CV | `express_cv_way`, `EXPRESS_CV_FEE` default 700 |
| 4) PowerPoint, 1,000 FCFA (prices confirmed by the owner, 2026-12-14); class/business, or defense "your school's cover and logos"; editable PowerPoint + PDF after payment | `express_ppt_kind`, `express_ppt_defense_ask`, `EXPRESS_PPT_FEE` default 1000 |
| 5) Scan a document to PDF, from 100 FCFA (1 to 3 pages, +25 a page after), up to 20 pages | `express_menu`, `doc_scan.BASE_XAF` 100, `EXTRA_PAGE_XAF` 25, CLAUDE.md `MAX_PAGES` 20 |
| The preview is watermarked; the clean file comes after payment | `express_preview_caption` |
| Pay with MTN MoMo or Orange Money | `express_pay_number` |
| WhatsApp number +237 654 359 222 | `app/static/scan.html` (`wa.me/237654359222`), the owner's own 50 s ad |
| kopia.online | the portal |

Not claimed: delivery times, turnaround ("in 5 minutes"), AI, coverage, partner schools, customer numbers.
The CV, letter, slides and scan shown on screen are illustrations labelled "Example" / "Exemple".
