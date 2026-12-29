# Jadwal mingguan (Notion)

- `plan.json`: the seven posts (day, hour, hook, shots, caption). `[ISI ...]` marks facts that are still missing.
- `ikan.html`, `ikan.js`: draw the pond fish (albino, bungkik, bawal, patin) and everything made with them: banner, icon, section bars, stamps with the jackpot amounts, category cards, and `kolam_ikan_obara.html`, a one-file pond for a Notion HTML block (WIB clock, day and night, click the water to feed, click a fish for its jackpot).
- `gif.py`: turns a folder of frames into a looping GIF. `python3 gif.py out/bar_kolam bar_kolam.gif 100`
- Original artwork. Font: Cherry Bomb One (OFL).

    node ikan.js out/
    ffmpeg -framerate 12 -i out/banner_ikan/%02d.png -vf "split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" -loop 0 banner_ikan.gif

Film clips used on the private Notion page are not stored here.
