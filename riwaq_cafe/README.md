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
| `src/assemble.sh` | composite of the story part |
| `src/intro.py`, `segment.sh` | the 10 s opening (`a` is the one used; `b`, `c`, `teaser.py`, `cloud.py`, `book.py` are the alternatives) |
| `src/city.py`, `nightfx.py`, `fx.py` | the closing: night city and the fireworks that draw the logo (`CLOSE=city` for its sounds in `audio.py`) |
| `src/riskshow.py`, `riskshow.html`, `riskshow.js` | the risk part (71 s, timed to the narration): four full-size 3D sets, one big message at a time that lands in its cell of the risk table, full-screen table at the end |
| `src/risks3d.py`, `risks3d.html`, `risks3d.js` | the earlier design of the risk part (not in the film) |
| `src/logo2d.py` | the brand book, drawn after the reference picture |
| `src/patch.py` | renders only the area around the logos into finished frames |
| `src/finale.py`, `logo_cam.py` | earlier light show closing, not used |

Film order (5:48): opening 10 s, story up to 1:10, cost baseline and risk register 1:55, rest of the story, night city closing 14.6 s.

Needs: `pip install bpy numpy`, Playwright, ffmpeg, `@fontsource/{poppins,cairo}` (path in `FONTS`).
