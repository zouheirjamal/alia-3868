# Alïa 3868 · City to Home reveal film

Remotion project (1920×1080, 60 fps, 81.6 s, original score from `python3 score.py`). Beats and brand sources: `STORYBOARD.md`.

    npm install
    npx remotion studio src/index.ts
    npx remotion render src/index.ts Reveal out/alia-3868-reveal.mp4 --crf=17
    python3 scan.py out/alia-3868-reveal.mp4    # flags glitched frames
    node stills.mjs 120 900 2000                # sample frames to out/sheet.jpg

Render with a chrome-headless-shell build (`--browser-executable=...`); full Chromium produced glitched frames.
`public/shots` are captures of the running tour and viewer. `renders/` holds a compressed copy of the film.
Prices and sales figures on screen are the product's sample data.
