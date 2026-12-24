import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
from PIL import Image
S = ROOT + "/fd16/out/"
H = os.path.dirname(ROOT) + "/Obara_Strike_V6/"
names = ["Obara_Strike_V6_1_SunsetStrike", "Obara_Strike_V6_2_TrioStrike", "Obara_Strike_V6_3_AlbinoNaik", "Obara_Strike_V6_4_StrikeMalam"]
pages = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4]
for i in pages:
    for x, suf in ((1, ""), (2, "_HD")):
        im = Image.open(S + "c26_x%d_%d.png" % (x, i)).convert("RGB")
        im.save(H + names[i - 1] + suf + ".jpg", quality=95, subsampling=0)
        print(names[i - 1] + suf, im.size)
