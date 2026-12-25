# 🎨 Art assets

Everything works without these (emoji symbols and a text title). Add them to give the project your own look.
After adding art, refresh the README screenshots: `python scripts/take_screenshots.py`

## 📋 The list

| # | File (exact name) | Size | Format | Notes |
|---|---|---|---|---|
| 1 | `app/static/img/symbols/cherry.png` | 256 × 256 | PNG, transparent | |
| 2 | `app/static/img/symbols/lemon.png` | 256 × 256 | PNG, transparent | |
| 3 | `app/static/img/symbols/bell.png` | 256 × 256 | PNG, transparent | |
| 4 | `app/static/img/symbols/star.png` | 256 × 256 | PNG, transparent | |
| 5 | `app/static/img/symbols/seven.png` | 256 × 256 | PNG, transparent | the only symbol with a character on it: "7" |
| 6 | `app/static/img/logo.png` | ~600 × 150 | PNG, transparent | wordmark "Slot Lab", replaces the text title |
| 7 | `app/static/img/background.jpg` | 1920 × 1080 | JPG | page background behind the cabinet; keep the centre calm and dark-ish |
| 8 | `app/static/img/favicon.png` | 64 × 64 | PNG | the browser-tab icon; a simplified symbol works best |
| 9 | `docs/images/banner.png` | 1280 × 640 | PNG | the top of the README, and GitHub's **social preview** (Settings → Social preview). Keep text and faces in the middle 1000 × 500, because edges get cropped |

**The symbols need all 5 files, or none.** The game only switches to images when the whole set is there.

## ✨ Prompt tips (for consistent results)

1. **Write one style line and paste it into every prompt**, so all 9 images look like one family. For example:
   > *"Style: \<your style\>, soft lighting, thick clean outlines, limited palette of \<3–4 colours\>, no text, centred on a fully transparent background, square, generous padding."*
2. Ask for the **symbols one per prompt**, but always mention *"same style as the previous symbols"*.
3. Ask for a **transparent background** explicitly. If you get a white one, remove it (e.g. with an online background remover) before saving.
4. **No text in the art** except the "7" and the logo. AI text is often misspelled.
5. Make the symbols readable when small: they're drawn at about 120 px.

## ⚠️ Keep it original
- Don't ask for the style of a real game, studio or brand.
  Your own style is safer for copyright **and** looks better in a portfolio.
- Add a line in the README credits: *"Art generated with ChatGPT."*

## 📸 Screenshots: real ones, not generated
`docs/images/game.png`, `game-mobile.png` and `api-docs.png` are taken from the running app by `scripts/take_screenshots.py`.
Keep them real: a portfolio screenshot should show what the code actually does.
