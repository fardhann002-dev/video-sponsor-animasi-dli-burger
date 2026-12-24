import sys
from PIL import Image
d = sys.argv[1]
names = sys.argv[2:]
out = Image.new('RGB', (450 * len(names), 600), 'white')
for i, n in enumerate(names):
    im = Image.open(f'{d}/src/{n}.jpg').convert('RGB')
    m = Image.open(f'{d}/mask/{n}.png').convert('L')
    c = Image.composite(im, Image.new('RGB', im.size, (255, 0, 255)), m)
    c.thumbnail((450, 600))
    out.paste(c, (i * 450, 0))
out.save(f'{d}/mask_chk.jpg', quality=85)
print('ok')
