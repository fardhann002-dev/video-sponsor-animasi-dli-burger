# Video 4: calm speed ramp with 3D words (60 fps, 120 BPM, 33 s)

Run inside `source/v5`. Raw footage is not in the repo (it holds GPS data); put it in `source/vid/dl2/`. Models go in `source/models/`: `rife422l.onnx` (RIFE 4.22 lite) and `isnet.onnx` (isnet-general-use). The words need three.js: `npm i three`, then `export THREE=path/to/node_modules/three`.

1. `shots.py`: the edit list. Per clip: poses on the beat (source second, slow-motion speed, zoom, tilt, lock point) and the gentle move that joins it to the clip before. `TEXT` lists the 3D words
2. `python3 edit.py info`: checks the list; `python3 edit.py src`: extracts the source frames and measures camera shake
3. `bash type.sh`: renders the 3D words (`type.js`, `type_shoot.js`); `bash prev.sh ../vid/v6/pv .333 0 1980`: quick preview; `python3 -I sheet.py folder out.jpg 150 0 660 10 11`: contact sheet
4. `bash all.sh ../vid/v6/f`: words, AI slow motion (`ai.py`), then every frame in 1080x1920
5. `bash finish.sh out.mp4`: sound (`sound.py`, no music) and final encode

How it stays easy on the eyes: camera and source time follow one soft bell-shaped speed curve, the camera moves about eight times slower than in the earlier version, and clips melt into each other. The OBARA sign keeps its place and size while day turns into night.

Font: Anton (SIL Open Font License, see `font/anton-LICENSE.txt`).
