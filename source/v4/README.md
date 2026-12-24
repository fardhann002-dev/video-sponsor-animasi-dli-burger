# Video 4: pure speed ramp on a 120 BPM grid

Run inside `source/v4`. Raw footage is not in the repo (it holds GPS data); put it in `source/vid/dl2/`. The subject cutouts need `source/models/isnet.onnx` (isnet-general-use from rembg).

1. `cells.py`: the edit list, one row per hit (clip, second, beats, hold speed, move, zoom)
2. `bash all.sh ../vid/v4/f 1`: renders every frame in 1080x1920 (`edit.py`); use `../vid/v4/pv .333` for a quick preview, `python3 sheet.py folder out.jpg 128 0 150 2 15` for a contact sheet
3. `bash finish.sh out.mp4`: sound (`sound.py`, footage audio + air rushes, no music) and final encode

`name.html` -> `name.png` is the only text, shown in the last two seconds.
