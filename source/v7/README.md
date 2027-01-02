# Videos 5 and 6: "Siang atau Malam" and "Narik Ikan" (60 fps, no music)

Run inside `source/v7`. Raw footage is not in the repo (it holds GPS data); put it in `source/vid/dl2/`. Needs `source/models/rife422l.onnx`, three.js (`export THREE=path/to/node_modules/three`) and Playwright (`NODE_PATH`).

Shared: `src.py` (extracts frames), `ai.py` / `ai.sh` (AI slow motion), `look.py` (colour: warm day, blue night), `snd.py` (sound tools), `type.sh` (3D words from `../v5/type.js`), `cover.py`, `finish.sh`, `all.sh` (everything in the background).

**Video 5, Siang atau Malam** (`wipe.py`, `soundA.py`)
1. `python3 -I reg.py park` (also `warung`, `pond`, `strike`): finds the same points in the day and the night footage and locks both onto each other, about 1 to 2 px off
2. `python3 wipe.py solve`: a smooth camera path that never shows an empty corner; `python3 wipe.py info` checks it
3. `LINE`, `DAY`, `NIGHT` in `wipe.py` hold the timing of the sliding sun/moon line. The sound of day and night crosses over with the line

**Video 6, Narik Ikan** (`shots.py`, `ramp.py`, `soundB.py`)
`ramp.py` is the calm speed-ramp engine of video 4 (`../v5/edit.py`), extended for several shots from one clip and for 3:4 footage. `python3 ramp.py stab` measures camera shake, `python3 ramp.py info` checks the edit list.
