# "Perfect home for a pet" Shorts (coded 3D)

A small 3D diorama that starts empty and fills up, one fix per problem. Built from a guide that measured a format that got 9.5M views.

- Format: hook with first fix, 4 loops of [problem you can see, why, "so you add X", how it works, "that's the X"], a false ending ("now it has everything... except"), a twist, a one-line rule, loops back to the empty set. 105-110 s.
- Look: flat toon colours + dark ink outlines (normal/ID pass), puffs of white balls on pop-ins, thought-bubble pictograms, name tags, lowercase captions.
- Tech: three.js page with `renderOut(t)` as a pure function of time, rendered with headless Chrome + ffmpeg (`render.js`). Voice: Kokoro + Whisper word timings in `data/vo.js`. Sound effects synthesized in `make_audio.py`.
- `npm i three@0.160.0 puppeteer-core @fontsource/poppins` to run.

Episode 1: hermit crab (lid, hygrometer, heat mat on the wall, deep substrate, spare shells, a roommate; twist: the "dead" crab is its molted skin).
