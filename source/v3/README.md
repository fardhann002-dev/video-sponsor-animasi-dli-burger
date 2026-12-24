# Video 3: speed ramp + 3D logo transitions

Run inside `source/v3`. Raw footage is not in the repo (it holds GPS data); put it in `source/vid/dl2/`.

1. `python3 ramp.py s1 s2 s3 s4 s6 s7 end r1 r2 r3 r4 r5`: speed-ramped frame sequences, defined in `shots.json`
2. `npm i three@0.187.0` in any folder, then set `THREE=<folder>/node_modules/three`
3. `node shoot.js ../vid/v3/out 0 813`: renders the 3D scene (`scene.js`) with the text (`index.html`); start 4 with `i 813 4` to run in parallel
4. `bash finish.sh out.mp4`: sound (`sound.py`, footage audio + effects, no music) and final encode

`img/logo1024.png` is the Obara logo for close-ups: detail averaged from 153 frames of the printed sign (`tools/logosr.py`), colours from the official 280px file (`tools/logofuse.py`).
