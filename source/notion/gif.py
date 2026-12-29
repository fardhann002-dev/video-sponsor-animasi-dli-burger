# python3 gif.py framesDir out.gif [msPerFrame] : transparent looping GIF
import sys, glob
from PIL import Image
F=[Image.open(f).convert('RGBA') for f in sorted(glob.glob(sys.argv[1]+'/*.png'))]
w,h=F[0].size
base=Image.new('RGB',(F[0].width,F[0].height*len(F)),'white')
for i,f in enumerate(F): base.paste(f,(0,i*f.height),f)
pal=base.quantize(255,dither=0); G=[]
for f in F:
    bg=Image.new('RGB',f.size,'white'); bg.paste(f,(0,0),f); q=bg.quantize(palette=pal,dither=0)
    q.paste(255,(0,0),f.getchannel('A').point(lambda a:255 if a<110 else 0)); G.append(q)
G[0].save(sys.argv[2],save_all=True,append_images=G[1:],duration=int(sys.argv[3]) if len(sys.argv)>3 else 70,loop=0,disposal=2,transparency=255,optimize=False)
