# Reel source (v2)

- `v2.html` — Three.js scene + animation timeline + post (DOF, bloom, glitch, whip blur, grade) + captions.
- `render.js` — Playwright frame renderer (`PAGE=v2.html OUT=v2 node render.js full`), serve this folder on :8765 first.
- `audio2.py` — sound design (SFX only, no music) → `audio2.wav`.

Deps: `npm i three@0.160.0 @fontsource/cairo@5.0.18 @fontsource/ibm-plex-mono@5.0.13`

Encode: `ffmpeg -framerate 30 -i v2frames/f_%05d.jpg -i audio2.wav -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest out.mp4`
