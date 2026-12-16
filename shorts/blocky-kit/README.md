# Blocky story kit

Blender (bpy 4.2, Workbench engine, flat colours) kit for Roblox-style story Shorts.

| File | What it does |
|---|---|
| `kit.py` | Parts, the `Character` R6 rig (walk, sit, wave, jump, shrink...), props, camera, render setup, `check_zfight()` |
| `sets.py` | Ready sets: living room, street, kid's room, kitchen, bathroom, classroom, stage |
| `faces.py` | Generates the face textures (smile, happy, wow, sad, worried, determined...) |
| `textures.py` | Posters, skies, board, drawings, pizza and other textures |
| `overlay.py` | 2D layer drawn with cairo: captions, bubbles, BOOP/POP, battery HUDs, counters, confetti... |
| `tts.py` / `align.py` | Kokoro voice per line, then Whisper word timings and a script check |

## Pipeline per episode
1. Script (about 200 words for a minute, short lines) in `lines_timed.txt` as `text|pause`
2. Voice: `tts.py` then `align.py` (must report no mismatches)
3. `shots.py`: one function per shot, timed to spoken words. Render a still of each shot and look at it first.
4. Render all shots, `compose.py` for overlays and captions, `audio.py` for music + sound effects
5. `assemble.sh`, then `qc.py` on the final file, then a 1 fps contact sheet check
