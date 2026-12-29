# Jadwal mingguan (Notion)

- `plan.json`: the seven posts (day, hour, hook, shots, caption). `[ISI ...]` marks facts that are still missing.
- `deco.html`, `deco.js`: draw the headers and the frog strip (original artwork, Mystery Quest font, OFL). `node deco.js out/`
- `gif.py`: turns `out/f/*.png` into the moving strip. `python3 gif.py out/f strip_kolam.gif`

Film stills used on the Notion page are linked from ghibli.jp and are not stored here.

`node kolam.js outDir` draws the moving pond: banner frames, moving headers, the hopping icon, and `kolam_kodok_obara.html`, a one-file pond for a Notion HTML block (WIB clock, day and night, click the water to feed the fish).
Headers and icon become GIFs with `gif.py`; the banner GIF is made with ffmpeg:

    ffmpeg -framerate 11.5 -i banner/%02d.png -vf "split[a][b];[a]palettegen=max_colors=200:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" -loop 0 banner_kolam.gif
