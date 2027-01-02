# Videos 5 and 6: "Siang atau Malam" and "Narik Ikan" (60 fps, timed to a song)

**The posted versions are the beat edits** (`jj.py`); the calm versions further down came first and were too slow for the songs.

Beat edit ("jedag-jedug"):
- `hits.py song48k.wav bpm firstBeat seconds out.json` finds every bass hit in the song
- `cutsA.py` (video 5) and `cutsB.py` (video 6) are the edit lists: which clip on which beat, speed, zoom, cut, words, voices
- `jj.py` renders them. What works: many short clips, a new one on almost every beat, joined by clean cuts. What did not: zooming on every hit (too much of the same), a different effect on every cut (confusing), and few long clips (dull). Each video keeps one transition of its own for the big moments: the sun/moon line in video 5 (`flips` in a locked pair, `sweep`), a slide left in video 6 (`pushL`); `zin` on the drop. Runs of half beats stay all day or all night so the picture does not flicker. Shots take the bass with a soft zoom (`p` = how strong). The engine can do more (`peekL`, `strips`, `iris`, `diag`, `blinds`, `flip`, `blink`, `subs`), use those sparingly. Nothing flashes white
- Clips to leave out: 6691 and most of 4218 (somebody smokes; 4218 is only used cropped to the net), 4203 from 18 to 32 s (school name on a shirt), 6675 (number plates)
- `soundjj.py out.wav [song.wav]` mixes the sound, `O=name bash alljj.sh` renders both videos into `vid/a8/name_cuts*` (resumes where it stopped, so use a new name for a new version); the covers come from `cover.py`

Run inside `source/v7`. Raw footage is not in the repo (it holds GPS data); put it in `source/vid/dl2/`. Needs `source/models/rife422l.onnx`, three.js (`export THREE=path/to/node_modules/three`) and Playwright (`NODE_PATH`).

Shared: `src.py` (extracts frames), `ai.py` / `ai.sh` (AI slow motion), `look.py` (colour: warm day, blue night), `snd.py` (sound tools), `type.sh` (3D words from `../v5/type.js`), `cover.py`, `finish.sh`, `all.sh` (everything in the background).

The songs are not in the repo (they belong to their makers). Both videos are timed so that the song starts at second 0, which also fits when the sound is picked inside TikTok:
- Video 5: "DJ Amnesia Style Babad", 117 BPM, first beat at .349 s, drop on beat 8 (4.45 s). `BT(n)` in `wipe.py` is the time of beat n
- Video 6: "Kyaza rmx", 120 BPM, drop on beat 16 (8.0 s)

`soundA.py` / `soundB.py out.wav song.wav` mixes the song with the real sound; without the song file you get the version to upload with the sound added in the app.

**Video 5, Siang atau Malam** (`wipe.py`, `soundA.py`)
1. `python3 -I reg.py park` (also `warung`, `pond`, `strike`): finds the same points in the day and the night footage and locks both onto each other, about 1 to 2 px off
2. `python3 wipe.py solve`: a smooth camera path that never shows an empty corner; `python3 wipe.py info` checks it
3. `LINE`, `DAY`, `NIGHT` in `wipe.py` hold the timing of the sliding sun/moon line. The sound of day and night crosses over with the line

**Video 6, Narik Ikan** (`shots.py`, `ramp.py`, `soundB.py`)
`ramp.py` is the calm speed-ramp engine of video 4 (`../v5/edit.py`), extended for several shots from one clip and for 3:4 footage. `python3 ramp.py stab` measures camera shake, `python3 ramp.py info` checks the edit list.
