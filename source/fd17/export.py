import os; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
O = os.path.dirname(ROOT) + '/Obara_Strike_V10_Jan27/'; os.makedirs(O, exist_ok=True)
for i, n in enumerate(['1_AlbinoMalam', '2_BungkikAkhirTahun', '3_PatinSiang'], 1):
    for x, s in ((1, ''), (2, '_HD')): im = Image.open(f'{ROOT}/fd17/out/v10x{x}_{i}.png').convert('RGB'); im.save(f'{O}Obara_Strike_V10_{n}{s}.jpg', quality=95, subsampling=0); print(n + s, im.size)
