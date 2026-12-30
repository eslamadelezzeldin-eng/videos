# Riwaq Café: project management film

3D construction film (Blender/Cycles through `bpy`), HTML motion graphics (Chromium) and a synthesised score.

| File | Role |
|---|---|
| `src/lib.py`, `props.py`, `scene.py` | modelling helpers, props and people, the building, timeline, cameras, lights |
| `src/render.py` | `render.py OUT 1280 5 final N K` renders worker K of N; `... stills t t` renders single times |
| `src/overlay.html`, `overlay.js` | English titles, plan scenes, HUD |
| `src/signs.js` | signage textures in `assets/` |
| `src/epic.py` | orchestral score of the final film |
| `src/audio.py` | music, sound effects, logo sting, timed from `sfx.json` |
| `src/assemble.sh` | final composite |

Needs: `pip install bpy numpy`, Playwright, ffmpeg, `@fontsource/{poppins,cairo}` (path in `FONTS`).
