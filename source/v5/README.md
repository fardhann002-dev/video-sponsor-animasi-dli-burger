# Video 4: smooth speed ramp (60 fps, 120 BPM)

Run inside `source/v5`. Raw footage is not in the repo (it holds GPS data); put it in `source/vid/dl2/`. Models go in `source/models/`: `rife422l.onnx` (RIFE 4.22 lite) and `isnet.onnx` (isnet-general-use).

1. `shots.py`: the edit list. Per clip: poses on the beat (source second, slow-motion speed, zoom, tilt, lock point) and the move that joins it to the clip before
2. `python3 edit.py info`: checks the list; `python3 edit.py src`: extracts the source frames and measures camera shake
3. `bash prev.sh ../vid/v5/pv .333`: quick preview; `python3 sheet.py folder out.jpg 120 0 240 3 16`: contact sheet
4. `bash all.sh ../vid/v5/f`: AI slow motion (`ai.py`), then every frame in 1080x1920
5. `bash finish.sh out.mp4`: sound (`sound.py`, no music) and final encode

How it stays smooth: camera and source time follow the same bell-shaped speed curve that starts and ends at zero, cuts sit at the peak of the curve, and the lock point (sign, fish, jersey) keeps its place and size on screen through a cut.
