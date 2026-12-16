# Shorts (TikTok + YouTube Shorts)

Animated Shorts made with code: no video AI, every frame rendered from scripts.
Two styles so far.

## Episodes

| # | Title | Style | Length | Result |
|---|---|---|---|---|
| 1 | He Could See Everyone's Battery | Blocky story | 0:36 | **Best so far: 5.4k views** |
| 2 | The Kid Who Could Undo One Thing A Day | Blocky story | 0:31 | posted |
| 3 | Every Lie Makes You Shorter | Blocky story | 1:00 | delivered (has the old hand flicker; fixed in the kit since) |
| 4 | He Could See How Many Times People Thought About Him | Blocky story | 1:04 | made Dec 16 |
| - | The Perfect Home for a Hermit Crab | Coded 3D pet home | 1:50 | test of the new style |

## Rules (from what we've learned)

- **Every video is at least 1 minute.** Hook in the first second, things get worse in the middle, a twist, a kind or funny ending.
- **New stories, not part 2s.** Same "The kid who could..." formula, a different power each time. These story titles beat "In this town" titles 3-6x on the channels we studied.
- **Narrator:** Kokoro TTS voice `am_adam` at speed 1.15 (free, offline). Faster than 1.15 garbles words.
- **Every final file is re-transcribed** with Whisper and compared to the script before posting.
- Write repeated sounds like "Pop pop pop pop." (no periods between). "Pop. Pop." comes out as "pub".
- **No flicker:** the kit refuses to render if two character parts sit in the same spot (`check_zfight()` in `blocky-kit/kit.py`).
- Captions: short phrases, safe area (not under the platform buttons), wide word spacing.
- Loudness -14 LUFS, 1080x1920, 30 fps, H.264.

## Folders

- `blocky-kit/`: the Blender character kit (R6 Roblox-style rig, faces, sets, overlays, captions, voice + alignment). Runs with `bpy` 4.2 (pip install bpy==4.2.*).
- `episodes/`: the script, shot list, compositor and sound for each blocky episode.
- `pet-homes-coded-3d/`: the hermit crab Short (three.js toon renderer + headless Chrome). See its README.
