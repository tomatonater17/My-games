---
name: blocky-story-video
description: Makes a narrated Roblox-style blocky 3D story Short (1080x1920, 30-45 s) with Blender: script with hook/twist/cliffhanger, verified voiceover, storyboard-as-code with reusable characters and sets, 2D battery/caption layer, scored sound design, and a QC pass. Use for "make a blocky story video", "In this town" / "The kid who could..." Shorts, or a new episode in this style.
---

# Blocky story video pipeline

Everything here was built and debugged on "He Could See Everyone's Battery". Reuse the kit; write only the
new episode's script, `shots.py`, the per-shot overlay block in `compose.py`, and the cue list in `audio.py`.

## 0. Requirements (install once)

- Python 3.11 with `pip install bpy==4.2.*` (Blender as a module; no Blender app needed)
- Python 3 with `cairocffi pillow numpy soundfile kokoro-onnx faster-whisper`
- Kokoro model files: `kokoro-v1.0.onnx` and `voices-v1.0.bin` from
  github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0) -> set `KOKORO_DIR`
- ffmpeg, and the Anton font (Google Fonts) installed system-wide

## 1. Story first (no rendering until this passes)

Write 12-14 short lines, 110-130 words, 30-45 s. Required beats:
1. **Hook in line 1** with the premise + a concrete number ("at one percent for three years").
2. **Rule of the world** in one line, then show it on several people.
3. **Escalation**: 3 quick beats with rising stakes/numbers (+5, +10, +20).
4. **Peak**, then a **twist that costs the hero something** (music stops here).
5. **Emotional payoff** (someone else acts).
6. **Cliffhanger** last line that invites comments (a new mystery). No "subscribe".
Score it: `python3 yt-human/humanizer.py score lines.txt` (>= 85). Write `lines_timed.txt`:
one line per narration line, `|pause` seconds after it (0.15 default; 0.8-1.4 before twists/endings).

## 2. Voice, verified

```bash
python3 scripts/tts.py am_adam 1.15 lines_timed.txt voice.wav     # Kokoro, free, offline
python3 scripts/align.py voice.wav                                  # must print "mismatches: none"
```
Kokoro **1.15x is the max clean speed** for am_adam; at 1.3x+ it swallows words ("My teacher" ->
"I teach her"). 1.15x on Kokoro sounds like ElevenLabs Adam at ~1.35x. `align.py` writes
`voice.wav.words.json` (per-word times) - every animation cue and caption is keyed to it.

## 3. Storyboard as code (`shots.py`)

One function per shot; shot boundaries `B` sit ~0.1 s before each line starts. Each shot:
build a set (`sets.py`), place `Character`s (`kit.py`), key actions with `S.f(wt(line, "word"))`,
and key the `Camera` (start -> end move). Rules:
- Every shot shows exactly what its line says. Vary angles: wide, tracking, low angle, OTS, close-up, POV.
- Nobody is ever frozen: `idle()`, blinks, head turns. React on the word ("asked" -> wow face).
- Recurring characters come only from `CAST` (same outfit/hair every shot). Add new ones there.
- Vertical frame: lens 24-30 wide, 32-40 medium, 42-50 close-up.

Kit API cheat sheet (degrees; +X arm is "R" = screen-right when facing camera):
`Character(who, loc, rotz)`, `.face(expr, f)` (smile happy big tired sad wow bored determined worried soft blank),
`.blink([f])`, `.pose(f, armL=(fwd, side), armR=..., legL=, legR=, head=(pitch_down, yaw_right, roll), torso=(lean, twist, side))`
(only keys what you pass), `.walk(f0, f1, p0, p1, carry=False)`, `.sit(f, seat_z)`, `.jump(f)`, `.wave(f)`, `.idle(f0, f1)`,
`.at(f, loc, rotz)`. `Camera(lens).at(f, pos, look, lens)`. Sets: `living(mode)`, `street(mode)`,
`kid_room(night)`, `dad_room()`, `kitchen()`, `bathroom()` (working mirror: mirrored twin via `mirror_pos`).

## 4. Look-check before the full render

```bash
python3.11 shots.py <i> <frame>   # one still per shot -> stills/, make a contact sheet and LOOK at it
```
Check: framing, faces readable, nobody clipping through furniture, reflection visible, no black floors,
no diagonal shadow bands.

## 5. Render

`./render_all.sh` (two workers, longest shots first). ~2.5-6 s/frame on a 2-core CPU box; a desktop is far faster.
Each shot also writes `anchors.json` (2D head positions per frame) for the overlay layer.

## 6. 2D layer + captions (`compose.py`, uses `overlay.py`)

Per shot: battery HUDs on heads (`hud`), `float_text` (+5%), `stamp` (FRIDAY), `confetti`, `rays`,
`glint`, `zzz`, `fog`, `empty_battery` (glitch), vignettes. Captions are **2-4 word phrases**
(`build_phrases`) with the spoken word highlighted; they auto-place to avoid faces/HUDs and stay inside
the mobile safe zone (y 230-1560). `python3 compose.py still <shot> <frame>` to preview; `python3 compose.py <shot>` to encode.

## 7. Sound (`audio.py`)

Music follows the story: upbeat (hook->peak), **tape-stop at the twist**, heartbeat/drone for the reveal,
warm piano for the payoff, ominous drone + glitch for the cliffhanger, **boom on the cut to black**.
SFX only on story moments (battery pops, charge chimes, impact at 100%, power-down during the drain).
Music auto-ducks under the voice.

## 8. Assemble + QC (never skip)

```bash
./assemble.sh final.mp4          # concat, mux, loudnorm -14 LUFS, prints specs
python3 qc.py final.mp4          # re-transcribes the FINAL audio: must say "MISMATCHES none"
```
Then pull 1 frame/second into contact sheets and look at every one: story order, character identity,
caption placement, HUD numbers match the narration, no glitches. Spec: 1080x1920, 30 fps, H.264, AAC 48 kHz.

## Known pitfalls (already solved in the kit - keep them solved)

- Software GL renders **textures black at grazing angles** -> floors/wall tiles are geometry (`floor_lines`,
  `checker_floor`, `wall_tiles`); textures only on things seen head-on (posters, TV, photos, faces).
- **Shadow-volume wedges** when an object sits behind/beside the camera -> `cull_camera_shadows()`.
- Set shadows are the main render cost -> `merge_static(max_caster=7.5)`; outdoor shots `set_shadows=False`.
- Studio lighting darkens floors -> the kit bakes Roblox-style face shading into materials and renders FLAT.
- `pose()` only keys what you pass (so `sit()` legs survive); `blink()` returns to the current face.
