import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
S = ROOT + "/fd15/"
H = os.path.dirname(ROOT) + "/"
m = [
    ("est2_x{}_1", "Obara_Hadiah_dan_Jam_Buka_Estetik_V2/Obara_Hadiah_Jackpot_Estetik_V2{}"),
    ("est2_x{}_2", "Obara_Hadiah_dan_Jam_Buka_Estetik_V2/Obara_We_Are_Open_Estetik_V2{}"),
    ("est_x{}_1", "Obara_Hadiah_dan_Jam_Buka_Estetik/Obara_Hadiah_Jackpot_Estetik{}"),
    ("est_x{}_2", "Obara_Hadiah_dan_Jam_Buka_Estetik/Obara_We_Are_Open_Estetik{}"),
    ("hadiah2_x{}_1", "Obara_Hadiah_dan_Jam_Buka_V2/Obara_Hadiah_Jackpot_V2{}"),
    ("open2_x{}_1", "Obara_Hadiah_dan_Jam_Buka_V2/Obara_We_Are_Open_V2{}"),
    ("hadiah_x{}_1", "Obara_Hadiah_dan_Jam_Buka/Obara_Hadiah_Jackpot{}"),
    ("open_x{}_1", "Obara_Hadiah_dan_Jam_Buka/Obara_We_Are_Open{}"),
]
for src, dst in m:
    for x, suf in ((1, ""), (2, "_HD")):
        im = Image.open(S + src.format(x) + ".png").convert("RGB")
        out = H + dst.format(suf) + ".jpg"
        im.save(out, quality=95, subsampling=0)
        print(out, im.size)
